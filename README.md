# Taiwan Weather GIS Dashboard (DIC-2)

> **CWA Government Open Data × SQLite Database × Leaflet GIS × Modern Web Architecture**

本專案為 **AIoT Data Analytics (DIC-2)** 實作成果，嚴格遵循 Gate-by-Gate 漸進式工程原則，建立一條完整的端到端真實氣象資料鏈：從中央氣象署（CWA）開放資料 API 擷取真實預報，經由 ETL 正規化存入 SQLite 本地資料庫，並以 Flask 後端 REST API 驅動前端 Leaflet GIS 互動地圖與 Chart.js 視覺化儀表板。

---

## 📅 今日工作總結報告 (Summary of Today's Work)

本日依照 [`plan.md`](file:///d:/0921temp/plan.md) 核心規範，依序完成了 **Gate 1、Gate 2、Gate 3** 的開發、除錯、效能優化與端到端驗收：

```text
[x] GATE 1: CWA Open Data API Acquisition  ────► PASS
[x] GATE 2: Data Engineering & SQLite ETL  ────► PASS
[x] GATE 3: Local Taiwan GIS Web Dashboard ────► PASS
```

### 1. 【Gate 1】CWA 政府開放資料串接與驗證 (Data Acquisition)
* **確定資料集**：選定中央氣象署官方預報資料集 `F-C0032-001`（一般天氣預報 - 今明 36 小時天氣預報）。
* **資安防護**：API Key 自 [`.env`](file:///d:/0921temp/.env) 動態讀取，嚴禁寫入程式碼或提交至 Git，建立 [`.gitignore`](file:///d:/0921temp/.gitignore) 與 [`.env.example`](file:///d:/0921temp/.env.example)。
* **SSL/TLS 憑證整合**：引入 Python `truststore` 銜接 Windows 系統安全憑證庫，徹底解決政府網域之 X.509 v3 憑證交握問題。
* **解析真實 JSON**：驗證 HTTP 200 回傳，解析全台 22 縣市之天氣現象（Wx）、最高溫（MaxT）、最低溫（MinT）、降雨機率（PoP）與預報時間區間。
* **最小案例驗證**：成功擷取並驗證「臺中市」完整三期預報資料，確認真實資料鏈通暢。

### 2. 【Gate 2】資料工程與 SQLite 資料庫建置 (Data Engineering)
* **資料庫建立**：實作 [`app/database.py`](file:///d:/0921temp/app/database.py) 建立 [`data/weather.db`](file:///d:/0921temp/data/weather.db) 及專案根目錄備份。
* **Schema 設計**：建立 `weather_forecasts` 資料表，涵蓋縣市名稱、空間座標（經緯度）、時間戳記、溫度數值與氣象指標。
* **ETL 管道與冪等性**：實作 [`app/cwa.py`](file:///d:/0921temp/app/cwa.py) 與 [`scripts/fetch_cwa.py`](file:///d:/0921temp/scripts/fetch_cwa.py)，建立 `UNIQUE(location_name, forecast_start, forecast_end)` 限制，並透過 `ON CONFLICT DO UPDATE` 實現安全 Upsert，多次執行不產生重複髒資料。
* **SQL 查詢驗證**：完成臺中市與全台 22 縣市的 SQL SELECT 檢驗，確保無 Mock/Fake 假資料。

### 3. 【Gate 3】本地臺灣 GIS 互動儀表板 (GIS Application)
* **後端 REST API**：實作 [`app/main.py`](file:///d:/0921temp/app/main.py)（Flask），提供縣市清單、各縣市詳細預報、即時摘要與簡化版 GeoJSON API。
* **空間地理資料整合**：下載並最佳化全台 22 縣市幾何邊界 [`static/data/taiwan.geojson`](file:///d:/0921temp/static/data/taiwan.geojson)（自 9.3MB 輕量化至 400KB），並全面正規化異體字（`台` ↔ `臺`）。
* **GIS 地圖與雙圖層支援**：
  * 使用 Leaflet 1.9.4 建構地圖，預設支援 **「☀️ 標準地圖 (OpenStreetMap)」** 與 **「🌙 暗色主題 (CartoDB Dark)」** 切換。
  * 全臺 22 縣市動態脈衝氣象標記（Pulsing Markers），顯示即時天氣 Emoji 與數值。
  * 縣市多邊形動態面量圖（Choropleth），支援最高溫、最低溫、降雨機率三種指標漸層熱力著色與 Hover 高亮。
* **互動儀表板與圖表**：
  * 左側控制面板支援全臺縣市切換與即時資訊卡片。
  * 整合 Chart.js 繪製 36 小時氣溫折線趨勢與降雨機率長條圖。
* **一鍵線上更新**：介面提供「⚡ 重新抓取 CWA」按鈕，可直接觸發後端 ETL 寫入資料庫並同步刷新地圖。

### 4. 關鍵工程除錯與韌性加固 (Debug & Hardening)
* **IIFE 作用域隔離**：解決 [`map.js`](file:///d:/0921temp/static/js/map.js) 與 [`app.js`](file:///d:/0921temp/static/js/app.js) 中重複宣告 `currentMetric` 導致的 JavaScript SyntaxError 崩潰。
* **前端資源本地化（Vendor Bundling）**：將 Leaflet 核心 JS/CSS 及 Chart.js 下載至 [`static/vendor/`](file:///d:/0921temp/static/vendor/) 本地伺服，杜絕外部 CDN 阻擋與 SRI 雜湊不匹配問題。
* **容器自適應與圖資尺寸重繪**：CSS 明確定義 `calc(100vh - 64px)`，並在 JS 加入 `map.invalidateSize()`，解決地圖容器高度坍塌與灰底問題。
* **強制版本快取破除（Cache Buster）**：所有靜態資源加上版本戳記 `?v=20260921_5`，避免瀏覽器讀取過期快取。

---

## 🏛️ 系統架構與資料流 (Architecture)

```text
       中央氣象署政府開放資料 (CWA Open Data)
                      │
                      │ REST API (JSON)
                      ▼
            ┌───────────────────┐
            │   ETL Pipeline    │
            │   (app/cwa.py)    │
            └─────────┬─────────┘
                      │
                      │ Upsert (Idempotent)
                      ▼
            ┌───────────────────┐
            │   SQLite 本地庫   │
            │ (data/weather.db) │
            └─────────┬─────────┘
                      │
                      │ SQL Query
                      ▼
            ┌───────────────────┐
            │  Flask 後端服務   │
            │   (app/main.py)   │
            └─────────┬─────────┘
                      │
                      │ JSON RESTful APIs
                      ▼
      ┌───────────────────────────────────┐
      │     前端臺灣 GIS 互動儀表板        │
      │                                   │
      │  • Leaflet 1.9.4 地圖圖層         │
      │  • 22 縣市 GeoJSON 面量著色圖      │
      │  • 即時氣象脈衝標記與互動彈窗      │
      │  • Chart.js 36 小時高低溫/降雨趨勢 │
      └───────────────────────────────────┘
```

---

## 🗄️ 資料庫結構 (Database Schema)

資料表名稱：`weather_forecasts`

| 欄位名稱 | 型態 | 說明 |
|---|---|---|
| `id` | INTEGER | 主鍵（自增 Primary Key） |
| `location_name` | TEXT | 縣市名稱（例如：臺中市、臺北市） |
| `latitude` | REAL | 地理中心緯度 |
| `longitude` | REAL | 地理中心經度 |
| `forecast_start` | TEXT | 預報起始時間 |
| `forecast_end` | TEXT | 預報結束時間 |
| `weather` | TEXT | 天氣現象描述（Wx） |
| `min_temp` | REAL | 最低溫度（°C） |
| `max_temp` | REAL | 最高溫度（°C） |
| `rain_probability` | REAL | 降雨機率（%） |
| `source` | TEXT | 資料來源（固定為 `CWA`） |
| `fetched_at` | TEXT | 資料擷取時間 |

> **索引與約束**：`UNIQUE(location_name, forecast_start, forecast_end)`，確保重疊預報時段能被平滑更新。

---

## 📂 專案檔案結構 (Repository Structure)

```text
0921temp/
├── .env                      # [安全忽略] CWA API 金鑰
├── .env.example              # API 金鑰範本
├── .gitignore                # Git 忽略清單（忽略 .env, *.db 等）
├── README.md                 # 專案總覽與本日成果總結
├── plan.md                   # 課程原始規範文件
├── requirements.txt          # Python 相依套件清單
│
├── app/
│   ├── __init__.py
│   ├── cwa.py                # CWA API 擷取、地理座標對照與 ETL 模組
│   ├── database.py           # SQLite Schema、連線與查詢模組
│   └── main.py               # Flask Web 後端與 REST API
│
├── scripts/
│   ├── init_db.py            # 初始化資料庫腳本
│   ├── fetch_cwa.py          # 手動執行 ETL 抓取氣象資料腳本
│   └── view_db.py            # 終端檢視 SQLite 氣象資料工具
│
├── static/
│   ├── css/
│   │   └── style.css         # 深色玻化（Glassmorphism）現代設計樣式表
│   ├── js/
│   │   ├── map.js            # Leaflet 地圖、GeoJSON 與標記邏輯 (IIFE 封裝)
│   │   └── app.js            # 儀表板連動、選單控制與 Chart.js 圖表 (IIFE 封裝)
│   ├── data/
│   │   └── taiwan.geojson    # 輕量化全臺 22 縣市多邊形地理資料
│   └── vendor/               # 本地化靜態第三方程式庫 (無需外網 CDN)
│       ├── chart.umd.min.js
│       └── leaflet/
│           ├── leaflet.css
│           ├── leaflet.js
│           └── images/
│
├── templates/
│   └── index.html            # 儀表板前端主要頁面
│
├── data/
│   └── weather.db            # [安全忽略] 本地 SQLite 氣象資料庫
├── weather.db                # 根目錄資料庫鏡像
│
└── test_gate1.py             # Gate 1 驗證腳本
└── test_gate2.py             # Gate 2 驗證腳本
└── test_gate3.py             # Gate 3 驗證腳本
```

---

## 🚀 本地快速啟動指南 (Quick Start)

### 1. 安裝環境相依套件
```bash
python -m pip install -r requirements.txt
```

### 2. 設定環境變數
複製 `.env.example` 為 `.env` 並填入中央氣象署 API 金鑰：
```bash
copy .env.example .env
```
編輯 `.env`：
```env
CWA_API_KEY=YOUR_REAL_CWA_API_KEY
```

### 3. 初始化資料庫並抓取最新氣象資料
```bash
python scripts/init_db.py
python scripts/fetch_cwa.py
```

### 4. 啟動 Web 服務
```bash
python app/main.py
```
啟動後打開瀏覽器訪問：**`http://127.0.0.1:5000`**

---

## 🧪 驗證與自動測試腳本 (Verification Scripts)

本專案提供針對 Gate 1 ~ Gate 3 的自動化獨立檢驗工具：

* **執行 Gate 1 檢驗（CWA API 串接）**：
  ```bash
  python test_gate1.py
  ```
* **執行 Gate 2 檢驗（SQLite ETL 與查詢）**：
  ```bash
  python test_gate2.py
  ```
* **執行 Gate 3 檢驗（Web 介面與 REST API）**：
  ```bash
  python test_gate3.py
  ```
* **終端直接瀏覽 SQLite 資料表內容**：
  ```bash
  python scripts/view_db.py
  ```

---

## 🔒 資訊安全檢查 (Security & Secret Check)
* [x] **無任何 API 金鑰洩漏**：`CWA_API_KEY` 僅留存於 [`.env`](file:///d:/0921temp/.env)，不進入版本控制。
* [x] **`.gitignore` 完整防護**：`.env`、`*.db`、`__pycache__/` 皆已明確設定忽略。
* [x] **完全真實資料**：所有數值均直接自 CWA 即時產生，拒絕使用假資料。
