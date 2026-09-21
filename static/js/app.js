/**
 * Main Application Logic for Taiwan Weather GIS Dashboard
 * Coordinates UI state, API calls, Chart.js trends, and Leaflet GIS interactions.
 */
(function () {
  "use strict";

  let currentLocation = "臺中市"; // Default initial target per plan
  let currentMetric = "maxt";
  let forecastChartInstance = null;
  let allLocationsData = [];

document.addEventListener("DOMContentLoaded", () => {
  // Initialize Leaflet Map
  window.gisMap.initMap((selectedCity) => {
    selectCity(selectedCity);
  });

  // Attach UI Event Listeners
  setupEventListeners();

  // Load Initial Data
  loadDashboardData();
});

function setupEventListeners() {
  const citySelect = document.getElementById("citySelect");
  citySelect.addEventListener("change", (e) => {
    selectCity(e.target.value);
  });

  // Metric pills
  const pillBtns = document.querySelectorAll(".pill-btn");
  pillBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      pillBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      currentMetric = btn.dataset.metric;
      
      // Update map styling & legend
      updateLegend(currentMetric);
      window.gisMap.updateMapData(allLocationsData, currentMetric, selectCity);
    });
  });

  // Refresh ETL button
  const refreshBtn = document.getElementById("btnRefresh");
  refreshBtn.addEventListener("click", async () => {
    refreshBtn.disabled = true;
    refreshBtn.innerHTML = `<span>⏳</span> 更新中...`;
    try {
      const res = await fetch("/api/etl/refresh", { method: "POST" });
      const data = await res.json();
      if (data.status === "success") {
        alert("CWA 資料庫已成功更新！");
        await loadDashboardData();
      } else {
        alert("更新失敗: " + data.message);
      }
    } catch (err) {
      alert("網路請求錯誤: " + err);
    } finally {
      refreshBtn.disabled = false;
      refreshBtn.innerHTML = `<span>⚡</span> 重新抓取 CWA`;
    }
  });
}

async function loadDashboardData() {
  try {
    // 1. Fetch all locations
    const locRes = await fetch("/api/weather/locations");
    const locJson = await locRes.json();
    populateCitySelect(locJson.locations || []);

    // 2. Fetch summary data for all 22 locations
    const sumRes = await fetch("/api/weather/summary");
    const sumJson = await sumRes.json();
    allLocationsData = sumJson.data || [];

    // 3. Update GIS Map
    window.gisMap.updateMapData(allLocationsData, currentMetric, selectCity);

    // 4. Load initial details for default city (臺中市)
    selectCity(currentLocation, false);
  } catch (err) {
    console.error("Failed to load dashboard data:", err);
  }
}

function populateCitySelect(locations) {
  const citySelect = document.getElementById("citySelect");
  citySelect.innerHTML = "";

  locations.forEach((loc) => {
    const opt = document.createElement("option");
    opt.value = loc;
    opt.textContent = loc;
    if (loc === currentLocation) opt.selected = true;
    citySelect.appendChild(opt);
  });
}

async function selectCity(cityName, fly = true) {
  currentLocation = cityName;
  const citySelect = document.getElementById("citySelect");
  if (citySelect) citySelect.value = cityName;

  // Fly to location on map
  if (fly) {
    window.gisMap.focusLocation(cityName);
  }

  // Fetch full 36-hour forecast for this location
  try {
    const res = await fetch(`/api/weather?location=${encodeURIComponent(cityName)}`);
    const json = await res.json();
    if (json.status === "success" && json.data) {
      updateSidebarCard(cityName, json.data);
      updateForecastChart(cityName, json.data);
    }
  } catch (err) {
    console.error(`Failed to fetch forecast for ${cityName}:`, err);
  }
}

function updateSidebarCard(cityName, forecastList) {
  if (!forecastList || forecastList.length === 0) return;
  const current = forecastList[0];

  document.getElementById("cardLocation").textContent = cityName;
  document.getElementById("cardForecastTime").textContent = `${current.forecast_start.slice(5, 16)} ~ ${current.forecast_end.slice(11, 16)}`;
  document.getElementById("cardWeatherDesc").textContent = current.weather;
  document.getElementById("cardWeatherIcon").textContent = window.gisMap.getWeatherEmoji(current.weather);
  document.getElementById("cardMaxTemp").textContent = `${current.max_temp}°`;
  
  document.getElementById("cardMinVal").textContent = `${current.min_temp} °C`;
  document.getElementById("cardMaxVal").textContent = `${current.max_temp} °C`;
  document.getElementById("cardRainVal").textContent = `${current.rain_probability} %`;
  document.getElementById("cardCoordsVal").textContent = `${current.latitude?.toFixed(3)}, ${current.longitude?.toFixed(3)}`;
}

function updateForecastChart(cityName, forecastList) {
  const ctx = document.getElementById("forecastChart")?.getContext("2d");
  if (!ctx) return;

  const labels = forecastList.map((f, i) => {
    const startHour = f.forecast_start.slice(11, 16);
    return `時段 ${i + 1} (${startHour})`;
  });

  const maxTemps = forecastList.map((f) => f.max_temp);
  const minTemps = forecastList.map((f) => f.min_temp);
  const rainPops = forecastList.map((f) => f.rain_probability);

  if (forecastChartInstance) {
    forecastChartInstance.destroy();
  }

  forecastChartInstance = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [
        {
          label: "最高溫 (°C)",
          data: maxTemps,
          borderColor: "#fb7185",
          backgroundColor: "rgba(251, 113, 133, 0.15)",
          borderWidth: 2.5,
          tension: 0.35,
          fill: true,
          pointBackgroundColor: "#fb7185",
          pointRadius: 4,
          yAxisID: "y"
        },
        {
          label: "最低溫 (°C)",
          data: minTemps,
          borderColor: "#38bdf8",
          backgroundColor: "rgba(56, 189, 248, 0.15)",
          borderWidth: 2.5,
          tension: 0.35,
          fill: true,
          pointBackgroundColor: "#38bdf8",
          pointRadius: 4,
          yAxisID: "y"
        },
        {
          label: "降雨機率 (%)",
          type: "bar",
          data: rainPops,
          backgroundColor: "rgba(99, 102, 241, 0.4)",
          borderColor: "#818cf8",
          borderWidth: 1,
          borderRadius: 4,
          yAxisID: "y1"
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: "index",
        intersect: false
      },
      plugins: {
        legend: {
          position: "top",
          labels: {
            color: "#94a3b8",
            boxWidth: 12,
            font: { family: "Outfit", size: 11 }
          }
        },
        tooltip: {
          backgroundColor: "rgba(15, 23, 42, 0.9)",
          titleColor: "#fff",
          bodyColor: "#cbd5e1",
          borderColor: "rgba(56, 189, 248, 0.3)",
          borderWidth: 1
        }
      },
      scales: {
        x: {
          grid: { color: "rgba(255, 255, 255, 0.05)" },
          ticks: { color: "#64748b", font: { size: 10 } }
        },
        y: {
          type: "linear",
          display: true,
          position: "left",
          grid: { color: "rgba(255, 255, 255, 0.05)" },
          ticks: { color: "#94a3b8", font: { size: 10 }, callback: (v) => `${v}°` }
        },
        y1: {
          type: "linear",
          display: true,
          position: "right",
          grid: { drawOnChartArea: false },
          min: 0,
          max: 100,
          ticks: { color: "#818cf8", font: { size: 10 }, callback: (v) => `${v}%` }
        }
      }
    }
  });
}

function updateLegend(metric) {
  const legendTitle = document.getElementById("legendTitle");
  const legendBar = document.getElementById("legendBar");
  const legendMin = document.getElementById("legendMin");
  const legendMax = document.getElementById("legendMax");

  if (metric === "maxt" || metric === "mint") {
    legendTitle.textContent = metric === "maxt" ? "最高溫 (°C)" : "最低溫 (°C)";
    legendBar.style.background = "linear-gradient(90deg, #3b82f6, #06b6d4, #10b981, #eab308, #f97316, #ef4444)";
    legendMin.textContent = "15°C";
    legendMax.textContent = "35°C";
  } else if (metric === "pop") {
    legendTitle.textContent = "降雨機率 (%)";
    legendBar.style.background = "linear-gradient(90deg, #334155, #0d9488, #0284c7, #2563eb, #7c3aed)";
    legendMin.textContent = "0%";
    legendMax.textContent = "100%";
  }
}
})();
