# DIC-2 — Taiwan Weather GIS Dashboard

> **CWA Open Data × Database × GIS × GitHub × Vercel**

**Course:** AIoT Data Analytics  
**Assignment:** DIC-2  
**Project Type:** Open Data / GIS Web Application  
**Development:** Antigravity + Vibe Coding  
**Source Control:** GitHub  
**Deployment:** Vercel  

---

# 1. Project Goal

建立一個 **Taiwan Weather GIS Dashboard**。

本專案從中央氣象署（CWA）取得真實政府開放氣象資料，
將資料經過 API、JSON Parsing 與 Data Processing 後，
儲存到 Database。

接著建立一個可以在本機執行的 Taiwan GIS Web，
把氣象資料依照實際地理位置顯示在台灣地圖上。

完成 Local Version 後：

1. Push Source Code 到 GitHub
2. GitHub 連接 Vercel
3. Vercel 自動 Build
4. Vercel 自動 Deploy
5. 產生 Public Website

---

# 2. Core Workflow

本專案只使用五個主要階段。

```text
① CWA API
      ↓
② CWA Data → Database
      ↓
③ Local Taiwan GIS Web
      ↓
④ GitHub
      ↓
⑤ Vercel Auto Deployment
```

完整資料流：

```text
┌──────────────────────────────┐
│  Central Weather             │
│  Administration — CWA       │
│  Government Open Data       │
└──────────────┬───────────────┘
               │
               │ REST API
               ▼
┌──────────────────────────────┐
│  STEP 1                      │
│  CWA API                     │
│                              │
│  Dataset                     │
│  Authorization              │
│  HTTP Request               │
│  JSON Response              │
└──────────────┬───────────────┘
               │
               │ JSON
               ▼
┌──────────────────────────────┐
│  STEP 2                      │
│  Data Processing            │
│                              │
│  Extract                    │
│  Parse                      │
│  Clean                      │
│  Transform                  │
│  Load                       │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  DATABASE                    │
│                              │
│  SQLite — Local             │
│                              │
│  Weather Forecast Data      │
└──────────────┬───────────────┘
               │
               │ Query
               ▼
┌──────────────────────────────┐
│  STEP 3                      │
│  Local Taiwan GIS Web       │
│                              │
│  Backend                    │
│  +                           │
│  Leaflet                    │
│  +                           │
│  OpenStreetMap              │
│  +                           │
│  Taiwan GeoJSON             │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│ Taiwan Weather GIS          │
│ Dashboard                   │
│                              │
│ Map                         │
│ Marker / Polygon            │
│ Weather Popup               │
│ Weather Information        │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│ STEP 4                       │
│ GitHub                       │
│                              │
│ Commit → Push               │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│ STEP 5                       │
│ Vercel                       │
│                              │
│ Auto Build                  │
│ Auto Deploy                 │
└──────────────┬───────────────┘
               │
               ▼
       PUBLIC WEBSITE
```

---

# 3. Five Learning Concepts

| Step | Technology | Concept |
|---|---|---|
| 1 | CWA API | Data Acquisition |
| 2 | Database | Data Engineering |
| 3 | GIS Web | Data Application |
| 4 | GitHub | Software Engineering |
| 5 | Vercel | Cloud / DevOps |

因此本專案不是單純製作 Weather Website。

學生實際學習的是：

```text
Open Data
   ↓
Data Acquisition
   ↓
Data Engineering
   ↓
GIS Application
   ↓
Software Engineering
   ↓
Cloud Deployment
```

---

# 4. STEP 1 — CWA API

## 4.1 Goal

從中央氣象署 CWA Open Data Platform
取得真實 Weather Forecast Data。

---

## 4.2 Workflow

```text
CWA Open Data
      ↓
Find Dataset
      ↓
CWA Authorization
      ↓
REST API
      ↓
HTTP Request
      ↓
JSON Response
```

---

## 4.3 Required Data

第一版至少需要取得：

- Location Name
- Forecast Date
- Forecast Time
- Weather Condition
- Minimum Temperature
- Maximum Temperature

如果 Dataset 提供，可以增加：

- Probability of Precipitation
- Relative Humidity
- Wind
- Apparent Temperature

---

## 4.4 Geographic Scope

第一階段優先完成：

```text
Taiwan
  ↓
County / City
```

例如：

```text
臺北市
新北市
桃園市
臺中市
臺南市
高雄市
...
```

完成縣市版本後，再視時間增加：

```text
County / City
      ↓
Township / District
```

不要一開始同時處理所有行政層級。

---

# 5. CWA API Key

CWA Authorization Key 屬於 Secret。

## NEVER

禁止：

```python
CWA_API_KEY = "REAL_API_KEY"
```

禁止將真正 Key 寫入：

```text
Python
JavaScript
README.md
design.md
GitHub
Screenshot
```

---

## Environment Variable

Local 使用：

```text
.env
```

內容：

```text
CWA_API_KEY=YOUR_CWA_API_KEY
```

程式：

```python
import os

CWA_API_KEY = os.getenv("CWA_API_KEY")

if not CWA_API_KEY:
    raise RuntimeError("CWA_API_KEY is not configured")
```

---

# 6. STEP 1 — First API Test

第一個程式只負責：

```text
Python
   ↓
CWA API
   ↓
JSON
   ↓
Terminal
```

不要在這一步建立：

- Database
- GIS
- Charts
- Vercel

---

## Example Structure

```python
import os
import requests

API_KEY = os.getenv("CWA_API_KEY")

if not API_KEY:
    raise RuntimeError("CWA_API_KEY is not configured")

url = "SELECTED_CWA_API_ENDPOINT"

headers = {
    "Authorization": API_KEY
}

response = requests.get(
    url,
    headers=headers,
    timeout=30
)

response.raise_for_status()

data = response.json()

print(data)
```

實際 CWA Endpoint 必須根據最後選定的 Dataset 建立。

不要 Guess Dataset ID。

---

# 7. STEP 1 PASS

只有以下條件全部成立才能進 STEP 2：

```text
[ ] CWA Dataset selected
[ ] API endpoint confirmed
[ ] API authorization works
[ ] HTTP request succeeds
[ ] HTTP status = 200
[ ] JSON received
[ ] Location data found
[ ] Forecast time found
[ ] Weather condition found
[ ] Minimum temperature found
[ ] Maximum temperature found
```

成功後：

```text
STEP 1 = PASS
```

---

# 8. STEP 2 — CWA Data → Database

## Goal

將 CWA API 的 Raw JSON：

```text
CWA JSON
```

轉換成：

```text
Structured Weather Data
```

並存入：

```text
Database
```

---

# 9. ETL Pipeline

本階段是一個簡單的 ETL。

```text
EXTRACT
   │
   │ CWA API
   ▼
Raw JSON
   │
   ▼
TRANSFORM
   │
   ├── Parse
   ├── Clean
   ├── Normalize
   └── Validate
   │
   ▼
Structured Weather Records
   │
   ▼
LOAD
   │
   ▼
Database
```

---

# 10. Local Database

第一版 Local Development 使用：

```text
SQLite
```

Database：

```text
weather.db
```

選擇 SQLite 的目的：

- 不需要 Database Server
- 安裝簡單
- 適合初學者
- 適合 Local Development
- 可以直接使用 SQL
- 容易觀察 Data Pipeline

---

# 11. Weather Database Schema

主要 Table：

```text
weather_forecasts
```

建議 Schema：

| Field | Type | Description |
|---|---|---|
| id | INTEGER | Primary Key |
| location_name | TEXT | 地區名稱 |
| latitude | REAL | 緯度 |
| longitude | REAL | 經度 |
| forecast_start | TEXT | Forecast Start |
| forecast_end | TEXT | Forecast End |
| weather | TEXT | Weather Condition |
| min_temp | REAL | Minimum Temperature |
| max_temp | REAL | Maximum Temperature |
| rain_probability | REAL | Rain Probability |
| source | TEXT | Data Source |
| fetched_at | TEXT | API Fetch Time |

---

# 12. Example Record

```text
location_name:
臺中市

latitude:
24.1477

longitude:
120.6736

forecast_start:
2026-09-22 06:00

forecast_end:
2026-09-22 18:00

weather:
多雲

min_temp:
25

max_temp:
32

rain_probability:
30

source:
CWA
```

---

# 13. Important Location Design

必須區分兩種資料：

```text
WEATHER DATA

臺中市
MaxT = 32
MinT = 25
Weather = 多雲
```

與：

```text
SPATIAL DATA

臺中市
Latitude
Longitude
Polygon
```

最後：

```text
Weather Data
      +
Spatial Data
      ↓
Location Join
      ↓
GIS Data
```

---

# 14. Database Test

例如：

```sql
SELECT
    location_name,
    min_temp,
    max_temp,
    weather
FROM weather_forecasts
WHERE location_name = '臺中市';
```

應該得到真實 CWA Data。

---

# 15. STEP 2 PASS

```text
[ ] CWA JSON parsed
[ ] Required fields extracted
[ ] Data normalized
[ ] SQLite created
[ ] weather_forecasts created
[ ] CWA data inserted
[ ] SQL SELECT works
[ ] Taichung data can be queried
[ ] Multiple locations can be queried
[ ] Duplicate strategy defined
[ ] No fake weather data used
```

完成：

```text
STEP 2 = PASS
```

---

# 16. STEP 3 — Local Taiwan GIS Web

## Goal

建立：

```text
http://localhost:xxxx
```

並顯示：

```text
Taiwan Weather GIS Dashboard
```

---

# 17. GIS Technology

第一版建議：

```text
Leaflet
+
OpenStreetMap
+
Taiwan GeoJSON
```

Frontend：

```text
HTML
CSS
JavaScript
```

Backend 可以使用：

```text
Python
```

實際 Framework 在 Implementation Phase 決定。

---

# 18. GIS Development Order

GIS 不要一次全部完成。

必須依序：

```text
3A
Empty Taiwan Map
      ↓ PASS

3B
One Location Marker
      ↓ PASS

3C
Weather Popup
      ↓ PASS

3D
Multiple Taiwan Locations
      ↓ PASS

3E
Database → GIS
      ↓ PASS

3F
Taiwan GeoJSON
      ↓ PASS

3G
Interactive Dashboard
```

---

# 19. STEP 3A — Taiwan Map

第一版：

```text
┌──────────────────────────────┐
│                              │
│                              │
│           TAIWAN             │
│                              │
│                              │
│       + Zoom                 │
│       - Zoom                 │
│                              │
└──────────────────────────────┘
```

必須可以：

- Zoom
- Pan

沒有 Weather Data 也沒關係。

---

# 20. STEP 3B — First Marker

第一個 Marker 建議：

```text
Taichung
```

概念：

```text
Latitude
+
Longitude
     ↓
Leaflet Marker
     ↓
Taiwan Map
```

---

# 21. STEP 3C — Weather Popup

點擊：

```text
● Taichung
```

顯示：

```text
┌──────────────────────┐
│ 臺中市               │
│                      │
│ Weather: 多雲        │
│ Min: 25°C            │
│ Max: 32°C            │
│ Rain: 30%            │
└──────────────────────┘
```

Weather Data 必須來自：

```text
Database
```

不是 hard-coded。

---

# 22. STEP 3D — Taiwan Locations

接著增加：

```text
Taipei
New Taipei
Taoyuan
Taichung
Tainan
Kaohsiung
...
```

GIS：

```text
              ● Taipei

          ● Taichung


              ● Tainan

               ● Kaohsiung
```

---

# 23. STEP 3E — Database → GIS

正式建立：

```text
SQLite
   ↓
SQL Query
   ↓
Backend
   ↓
JSON
   ↓
Frontend
   ↓
Leaflet
   ↓
GIS Marker
```

這是 DIC-2 最重要的 Integration Milestone。

---

# 24. STEP 3F — Taiwan GeoJSON

進階：

```text
Taiwan GeoJSON
      +
Weather Database
      ↓
Join by Location Name
      ↓
County Polygon
      ↓
Weather GIS
```

例如：

```text
臺中市 Weather
      +
臺中市 Polygon
      ↓
Weather Polygon
```

---

# 25. Final GIS UI

目標介面：

```text
┌──────────────────────────────────────────────┐
│        Taiwan Weather GIS Dashboard          │
├───────────────┬──────────────────────────────┤
│               │                              │
│ City          │                              │
│ [臺中市 ▼]    │        TAIWAN GIS            │
│               │                              │
│ Date          │      ● Weather Locations     │
│ [Date ▼]      │                              │
│               │                              │
│ Metric        │                              │
│ [MaxT ▼]      │                              │
│               │                              │
├───────────────┴──────────────────────────────┤
│                                              │
│ Selected Location: 臺中市                    │
│                                              │
│ Weather: 多雲                                │
│ Min: 25°C                                    │
│ Max: 32°C                                    │
│ Rain: 30%                                    │
│                                              │
├──────────────────────────────────────────────┤
│          Weather Forecast Chart              │
│                                              │
│  MaxT       ●──●──●──●                       │
│  MinT       ○──○──○──○                       │
│                                              │
└──────────────────────────────────────────────┘
```

---

# 26. STEP 3 PASS

```text
[ ] Local server starts
[ ] Browser opens application
[ ] Taiwan map appears
[ ] Zoom works
[ ] Pan works
[ ] Marker appears
[ ] Marker location correct
[ ] Popup works
[ ] Weather data comes from database
[ ] Multiple locations work
[ ] City selection works
```

Optional：

```text
[ ] Taiwan GeoJSON
[ ] County polygons
[ ] Temperature visualization
[ ] Rain visualization
[ ] Forecast chart
```

完成：

```text
STEP 3 = PASS
```

---

# 27. STEP 4 — GitHub

只有 Local Application 完成後，
才進 GitHub Stage。

Workflow：

```text
Local Project
     ↓
git init
     ↓
git add
     ↓
git commit
     ↓
git push
     ↓
GitHub Repository
```

---

# 28. Repository Structure

建議：

```text
AIoT-DIC2-Taiwan-Weather-GIS/
│
├── README.md
├── design.md
├── requirements.txt
├── .gitignore
├── .env.example
│
├── app/
│   ├── main.py
│   ├── cwa.py
│   ├── database.py
│   └── models.py
│
├── scripts/
│   ├── init_db.py
│   └── fetch_cwa.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   ├── js/
│   │   ├── app.js
│   │   └── map.js
│   │
│   └── data/
│       └── taiwan.geojson
│
├── data/
│   └── weather.db
│
└── tests/
    ├── test_cwa.py
    ├── test_database.py
    └── test_api.py
```

可以依最後選定 Framework 調整，
但不要在沒有理由的情況下建立複雜架構。

---

# 29. .gitignore

至少：

```gitignore
.env
.venv/
venv/
__pycache__/
*.pyc
.DS_Store
```

是否 Commit：

```text
weather.db
```

必須明確決定。

正式 Production 不應依賴 Repository 中的 SQLite file
作為持續更新的 Cloud Database。

---

# 30. GitHub Security Check

Push 前必須檢查：

```text
[ ] No CWA API Key
[ ] No .env
[ ] No Password
[ ] No Token
[ ] No Secret
```

如果任何 Secret 曾經被 Commit，
不能只 Delete File。

必須視為：

```text
Secret Exposed
```

並 Rotate / Replace 該 Secret。

---

# 31. STEP 4 PASS

```text
[ ] Repository created
[ ] README.md exists
[ ] design.md exists
[ ] Source code committed
[ ] Source code pushed
[ ] .gitignore works
[ ] .env not pushed
[ ] API key not exposed
[ ] Repository can be cloned
```

完成：

```text
STEP 4 = PASS
```

---

# 32. STEP 5 — Vercel Auto Deployment

## Goal

建立：

```text
Developer
    ↓
Git Push
    ↓
GitHub
    ↓
Vercel
    ↓
Auto Build
    ↓
Auto Deploy
    ↓
Public Website
```

---

# 33. Vercel Workflow

```text
GitHub Repository
       ↓
Import Project
       ↓
Configure Build
       ↓
Environment Variables
       ↓
Deploy
       ↓
Public URL
```

Vercel Environment Variable：

```text
CWA_API_KEY
```

真正的 Value 只存在：

```text
Local .env
```

以及：

```text
Vercel Environment Variables
```

不放在 GitHub。

---

# 34. Auto Deployment

完成 GitHub ↔ Vercel Connection 後：

```text
Modify Code
    ↓
git add .
    ↓
git commit
    ↓
git push
    ↓
GitHub
    ↓
Vercel Detects New Commit
    ↓
Build
    ↓
Deploy
    ↓
Website Updated
```

這就是本課程要理解的基本：

```text
CI/CD
```

概念。

---

# 35. IMPORTANT — SQLite and Vercel

Local SQLite 非常適合 STEP 2–3。

但是：

```text
Local SQLite
```

不能直接被視為：

```text
Production Persistent Cloud Database
```

因此必須分開理解：

```text
LOCAL
─────

CWA
 ↓
ETL
 ↓
SQLite
 ↓
Local GIS
```

與：

```text
PRODUCTION
──────────

Browser
 ↓
Vercel
 ↓
Server/API
 ↓
CWA / Cloud Data Source
 ↓
GIS
```

---

# 36. DIC-2 Deployment Levels

## Level A — Required

學生必須完成：

```text
LOCAL

CWA
 ↓
SQLite
 ↓
GIS
```

以及：

```text
CLOUD

GitHub
 ↓
Vercel
 ↓
Public GIS Web
```

---

## Level B — Advanced / Bonus

如果要求 Production 也持續儲存 Weather Data：

```text
CWA
 ↓
ETL
 ↓
Cloud Database
 ↓
Backend API
 ↓
Vercel
 ↓
GIS
```

Cloud Database Provider 不在本設計階段硬編碼。

在 STEP 5 實作時，
再根據：

- Vercel compatibility
- Free tier
- Ease of teaching
- SQL support
- Persistence

選擇。

---

# 37. Development Rule

## DO NOT BUILD EVERYTHING AT ONCE

Antigravity 不可以收到：

> Build the complete CWA GIS project.

然後一次產生整個系統。

必須使用：

```text
BUILD
 ↓
RUN
 ↓
TEST
 ↓
VERIFY
 ↓
PASS
 ↓
NEXT
```

---

# 38. Development Gates

```text
GATE 1

CWA API
   ↓
JSON

PASS?
   │
 YES
   ↓

GATE 2

JSON
 ↓
SQLite

PASS?
   │
 YES
   ↓

GATE 3

SQLite
 ↓
Local GIS

PASS?
   │
 YES
   ↓

GATE 4

Local Project
 ↓
GitHub

PASS?
   │
 YES
   ↓

GATE 5

GitHub
 ↓
Vercel

PASS?
   │
 YES
   ↓

DIC-2 COMPLETE
```

---

# 39. Antigravity Rule

每一次只實作一個 Gate。

例如 STEP 1：

```text
We are implementing DIC-2 STEP 1 only.

Goal:
Retrieve real weather forecast data from the Taiwan
Central Weather Administration Open Data API.

Tasks:
1. Inspect the current repository.
2. Identify the selected CWA dataset and endpoint.
3. Read CWA_API_KEY from an environment variable.
4. Send the API request.
5. Validate HTTP status.
6. Parse JSON.
7. Print a small sample containing:
   - location
   - forecast time
   - weather
   - minimum temperature
   - maximum temperature

Do NOT implement:
- database
- GIS
- charts
- GitHub deployment
- Vercel

After implementation:
RUN the program.

Report:
PASS or FAIL

Do not move to STEP 2 until STEP 1 passes.
```

---

# 40. Data Integrity

禁止為了讓 UI 看起來正常而製造假的 Weather Data。

資料必須可以追溯：

```text
GIS Display
    ↓
Database Record
    ↓
ETL
    ↓
CWA JSON
    ↓
CWA Open Data
```

如果沒有資料：

```text
No weather data available
```

不要 Guess。

---

# 41. Error Handling

至少處理：

### Missing API Key

```text
CWA_API_KEY is not configured.
```

### CWA API Error

```text
Unable to retrieve CWA weather data.
```

### Invalid JSON

```text
Invalid CWA API response.
```

### Database Error

```text
Unable to access weather database.
```

### No Location Data

```text
No weather data available for this location.
```

前端不應因為單一 API / Database Error
而顯示空白頁。

---

# 42. Final Deliverables

學生最後繳交：

## A. GitHub Repository

完整 Source Code。

## B. README.md

至少包含：

```text
Project Overview
Architecture
CWA Data Source
Installation
Environment Variables
Run Locally
Database
GIS
Deployment
Screenshots
```

## C. CWA API Demonstration

證明：

```text
CWA → JSON
```

## D. Database Demonstration

證明：

```text
CWA → SQLite
```

## E. GIS Demonstration

證明：

```text
SQLite → GIS
```

## F. Vercel URL

證明：

```text
GitHub → Vercel → Public Web
```

---

# 43. Definition of Done

只有五個主要 Gate 全部完成，
DIC-2 才算 DONE。

```text
┌────────────────────────────┐
│ PASS ① CWA API             │
└──────────────┬─────────────┘
               ↓
┌────────────────────────────┐
│ PASS ② CWA → Database      │
└──────────────┬─────────────┘
               ↓
┌────────────────────────────┐
│ PASS ③ Local Taiwan GIS    │
└──────────────┬─────────────┘
               ↓
┌────────────────────────────┐
│ PASS ④ GitHub              │
└──────────────┬─────────────┘
               ↓
┌────────────────────────────┐
│ PASS ⑤ Vercel              │
└──────────────┬─────────────┘
               ↓

        DIC-2 COMPLETE
```

---

# 44. Final Architecture

```text
             GOVERNMENT OPEN DATA
                     │
                     ▼
              ┌─────────────┐
              │     CWA     │
              │  REST API   │
              └──────┬──────┘
                     │
                    JSON
                     │
                     ▼
              ┌─────────────┐
              │     ETL     │
              │             │
              │ Extract     │
              │ Transform   │
              │ Load        │
              └──────┬──────┘
                     │
                     ▼
              ┌─────────────┐
              │  DATABASE   │
              │             │
              │   SQLite    │
              │   Local     │
              └──────┬──────┘
                     │
                     ▼
              ┌─────────────┐
              │   BACKEND   │
              │     API     │
              └──────┬──────┘
                     │
                    JSON
                     │
                     ▼
              ┌─────────────┐
              │  FRONTEND   │
              │             │
              │ HTML/CSS/JS │
              └──────┬──────┘
                     │
                     ▼
              ┌─────────────┐
              │     GIS     │
              │             │
              │   Leaflet   │
              │    OSM      │
              │   GeoJSON   │
              └──────┬──────┘
                     │
                     ▼
        TAIWAN WEATHER GIS DASHBOARD
                     │
                     ▼
                  GitHub
                     │
                     ▼
                  Vercel
                     │
                     ▼
               PUBLIC WEBSITE
```

---

# 45. DIC-1 → DIC-2 → Next Stage

```text
DIC-1
────────────

Personal Page
     ↓
HTML / CSS / JS
     ↓
GitHub
     ↓
Web
```

↓

```text
DIC-2
────────────

CWA Open Data
     ↓
API / JSON
     ↓
Database
     ↓
GIS
     ↓
GitHub
     ↓
Vercel
```

↓

```text
NEXT
────────────

CRISP-DM
     ↓
Data Understanding
     ↓
Data Preparation
     ↓
Machine Learning
     ↓
Evaluation
     ↓
Deployment
```

DIC-2 因此是從：

> **Web Development**

進入：

> **Data Application**

再進入：

> **Machine Learning / Data Analytics**

的重要橋樑。

---

# 46. Project Principle

本專案的核心不是：

> AI 幫我生出一個漂亮的天氣網站。

而是讓學生真正理解：

```text
Where does the data come from?
            ↓
How do we retrieve it?
            ↓
How do we store it?
            ↓
How do we query it?
            ↓
How do we connect it to location?
            ↓
How do we visualize it?
            ↓
How do we version the software?
            ↓
How do we deploy it?
```

最終核心主線：

> **CWA → Database → GIS → GitHub → Vercel**