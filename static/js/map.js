/**
 * Leaflet GIS Map Management Module for Taiwan Weather GIS Dashboard
 * Handles Leaflet map initialization, CartoDB/OSM tiles, Taiwan GeoJSON choropleth,
 * custom pulsing weather markers, and map interactions.
 */
(function () {
  "use strict";

  let mapInstance = null;
  let geojsonLayer = null;
  let markerLayerGroup = null;
  let currentMetric = "maxt"; // 'maxt', 'mint', 'pop'
  let weatherSummaryData = {}; // keyed by location_name

// Color scale interpolators
function getTemperatureColor(temp) {
  if (temp === null || temp === undefined) return "#475569";
  if (temp >= 33) return "#ef4444"; // red
  if (temp >= 30) return "#f97316"; // orange
  if (temp >= 27) return "#eab308"; // yellow
  if (temp >= 24) return "#10b981"; // emerald
  if (temp >= 21) return "#06b6d4"; // cyan
  return "#3b82f6"; // blue
}

function getRainColor(pop) {
  if (pop === null || pop === undefined) return "#475569";
  if (pop >= 80) return "#7c3aed"; // violet
  if (pop >= 60) return "#2563eb"; // blue
  if (pop >= 40) return "#0284c7"; // light blue
  if (pop >= 20) return "#0d9488"; // teal
  return "#334155"; // low rain / slate
}

function getWeatherEmoji(weatherDesc) {
  if (!weatherDesc) return "☀️";
  if (weatherDesc.includes("晴時多雲") || weatherDesc.includes("多雲時晴")) return "⛅";
  if (weatherDesc.includes("晴")) return "☀️";
  if (weatherDesc.includes("雷")) return "⛈️";
  if (weatherDesc.includes("陣雨") || weatherDesc.includes("短暫雨") || weatherDesc.includes("雨")) return "🌧️";
  if (weatherDesc.includes("陰")) return "☁️";
  if (weatherDesc.includes("多雲")) return "🌥️";
  if (weatherDesc.includes("霧")) return "🌫️";
  return "🌤️";
}

function initMap(onSelectLocationCallback) {
  if (typeof L === "undefined") {
    console.error("Leaflet library (L) is not loaded!");
    alert("Leaflet 地圖核心程式尚未載入完成，請確認網路連線或重新整理頁面。");
    return null;
  }

  // Center of Taiwan for All Taiwan view (Plan §22-§25)
  const taiwanCenter = [23.75, 120.95];
  
  mapInstance = L.map("map", {
    center: taiwanCenter,
    zoom: 7.8,
    minZoom: 6,
    maxZoom: 14,
    zoomControl: false
  });

  // Zoom control top-right
  L.control.zoom({ position: "topright" }).addTo(mapInstance);

  // 1. OpenStreetMap Layer (High reliability)
  const osmLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
  });

  // 2. CartoDB Dark Matter Layer (High aesthetics)
  const cartoDarkLayer = L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
    attribution: '&copy; <a href="https://carto.com/">CARTO</a> &copy; <a href="https://openstreetmap.org">OSM</a>',
    subdomains: "abcd",
    maxZoom: 19
  });

  // Add CartoDB Dark by default, with OSM as fallback
  cartoDarkLayer.addTo(mapInstance);

  // Add Layer Switcher Control so user can choose tile theme
  const baseMaps = {
    "🌙 暗色主題 (CartoDB Dark)": cartoDarkLayer,
    "☀️ 標準地圖 (OpenStreetMap)": osmLayer
  };
  L.control.layers(baseMaps, null, { position: "topright" }).addTo(mapInstance);

  markerLayerGroup = L.layerGroup().addTo(mapInstance);

  // Fix grey map / size calculation issue in flexbox
  setTimeout(() => { if (mapInstance) mapInstance.invalidateSize(); }, 150);
  setTimeout(() => { if (mapInstance) mapInstance.invalidateSize(); }, 500);
  setTimeout(() => { if (mapInstance) mapInstance.invalidateSize(); }, 1200);
  window.addEventListener("resize", () => { if (mapInstance) mapInstance.invalidateSize(); });

  // Load GeoJSON
  loadTaiwanGeoJSON(onSelectLocationCallback);

  return mapInstance;
}

function loadTaiwanGeoJSON(onSelectCallback) {
  fetch("/api/weather/geojson")
    .then((res) => res.json())
    .then((geoData) => {
      geojsonLayer = L.geoJSON(geoData, {
        style: styleFeature,
        onEachFeature: (feature, layer) => {
          const rawName = feature.properties.COUNTYNAME || feature.properties.name || "";
          const countyName = rawName.replace(/台/g, "臺");
          
          layer.on({
            mouseover: (e) => {
              const l = e.target;
              l.setStyle({
                weight: 3,
                color: "#38bdf8",
                fillOpacity: 0.85
              });
              if (!L.Browser.ie && !L.Browser.opera && !L.Browser.edge) {
                l.bringToFront();
              }
            },
            mouseout: (e) => {
              geojsonLayer.resetStyle(e.target);
            },
            click: () => {
              if (onSelectCallback && countyName) {
                onSelectCallback(countyName);
              }
            }
          });
        }
      }).addTo(mapInstance);
      if (mapInstance) mapInstance.invalidateSize();
    })
    .catch((err) => console.error("Error loading GeoJSON:", err));
}

function styleFeature(feature) {
  const rawName = feature.properties.COUNTYNAME || feature.properties.name || "";
  const countyName = rawName.replace(/台/g, "臺");
  const weather = weatherSummaryData[countyName] || weatherSummaryData[rawName];
  let fillColor = "#1e293b";

  if (weather) {
    if (currentMetric === "maxt") {
      fillColor = getTemperatureColor(weather.max_temp);
    } else if (currentMetric === "mint") {
      fillColor = getTemperatureColor(weather.min_temp);
    } else if (currentMetric === "pop") {
      fillColor = getRainColor(weather.rain_probability);
    }
  }

  return {
    fillColor: fillColor,
    weight: 1.2,
    opacity: 1,
    color: "rgba(255, 255, 255, 0.2)",
    fillOpacity: 0.6
  };
}

function updateMapData(summaryList, metric, onSelectCallback) {
  currentMetric = metric || currentMetric;
  weatherSummaryData = {};

  // Map into dictionary
  summaryList.forEach((item) => {
    weatherSummaryData[item.location_name] = item;
  });

  // Re-style GeoJSON if loaded
  if (geojsonLayer) {
    geojsonLayer.eachLayer((layer) => {
      layer.setStyle(styleFeature(layer.feature));
    });
  }

  // Update Markers for all 22 Taiwan locations
  if (markerLayerGroup) {
    markerLayerGroup.clearLayers();

    summaryList.forEach((item) => {
      if (!item.latitude || !item.longitude) return;

      const emoji = getWeatherEmoji(item.weather);
      let metricVal = `${item.max_temp}°C`;
      if (currentMetric === "mint") metricVal = `${item.min_temp}°C`;
      if (currentMetric === "pop") metricVal = `${item.rain_probability}%`;

      const isSelected = item.location_name === "臺中市";
      const pulseClass = isSelected ? "marker-pulse" : "";

      const customIcon = L.divIcon({
        className: "cwa-marker-wrapper",
        html: `
          <div class="cwa-marker ${pulseClass}" id="marker-${item.location_name}">
            <div class="marker-pill">
              <span class="marker-icon">${emoji}</span>
              <span class="marker-temp">${metricVal}</span>
            </div>
            <div class="marker-dot"></div>
          </div>
        `,
        iconSize: [60, 36],
        iconAnchor: [30, 34]
      });

      const marker = L.marker([item.latitude, item.longitude], { icon: customIcon });

      // Rich Popup matching Plan §21
      const popupHtml = `
        <div class="popup-card">
          <div class="popup-title">● ${item.location_name}</div>
          <div class="popup-desc">${emoji} Weather: ${item.weather}</div>
          <div class="popup-row"><span>Min:</span><span class="popup-val">${item.min_temp}°C</span></div>
          <div class="popup-row"><span>Max:</span><span class="popup-val">${item.max_temp}°C</span></div>
          <div class="popup-row"><span>Rain:</span><span class="popup-val">${item.rain_probability}%</span></div>
          <div class="popup-row"><span>時段:</span><span class="popup-val" style="font-size:0.7rem">${item.forecast_start.slice(5, 16)}</span></div>
        </div>
      `;
      marker.bindPopup(popupHtml);

      marker.on("click", () => {
        if (onSelectCallback) {
          onSelectCallback(item.location_name);
        }
      });

      markerLayerGroup.addLayer(marker);
    });
  }
}

function focusLocation(locationName) {
  const data = weatherSummaryData[locationName];
  if (data && data.latitude && data.longitude && mapInstance) {
    mapInstance.flyTo([data.latitude, data.longitude], 9.5, {
      duration: 1.2
    });
    
    // Open marker popup if found
    if (markerLayerGroup) {
      markerLayerGroup.eachLayer((marker) => {
        const latLng = marker.getLatLng();
        if (Math.abs(latLng.lat - data.latitude) < 0.001 && Math.abs(latLng.lng - data.longitude) < 0.001) {
          marker.openPopup();
        }
      });
    }
  }
}

  window.gisMap = {
    initMap,
    updateMapData,
    focusLocation,
    getWeatherEmoji
  };
})();
