<script setup>
import { onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import markerIcon from "../assets/location-marker-transparent.png";
import { useLanguage } from "../composables/language";
import { storeLocations } from "../data/locations";
import { loadGoogleMaps } from "../services/googleMaps";

const route = useRoute();
const router = useRouter();

const mapElement = ref(null);
const mapError = ref("");
const statusMessage = ref("");
const displayedLocations = ref([]);
const { t } = useLanguage();

let map;
let geocoder;
let markers = [];
let hoverOverlay;
let MarkerHoverOverlay;

function createMarkerHoverOverlayClass() {
  return class extends window.google.maps.OverlayView {
    constructor(position, store) {
      super();
      this.position = position;
      this.store = store;
      this.element = null;
    }

    onAdd() {
      this.element = document.createElement("div");
      this.element.className = "marker-hover-card";
      this.element.innerHTML = `
        <strong>${this.store.displayName || this.store.name}</strong>
        <span>${this.store.address}</span>
      `;
      this.getPanes().floatPane.appendChild(this.element);
    }

    draw() {
      const projection = this.getProjection();
      const point = projection.fromLatLngToDivPixel(this.position);
      if (!point || !this.element) {
        return;
      }
      this.element.style.left = `${point.x}px`;
      this.element.style.top = `${point.y}px`;
    }

    onRemove() {
      this.element?.remove();
      this.element = null;
    }
  };
}

const storeLocationsWithMeta = [
  {
    ...storeLocations.find((store) => store.id === 1),
    phone: "(858) 523-9834",
    hours: "Daily: 6:00 AM - 12:00 AM",
    lat: 32.97991300033398,
    lng: -117.24948649815053
  },
  {
    ...storeLocations.find((store) => store.id === 2),
    phone: "(925) 925-7129",
    hours: "Daily: 6:00 AM - 12:00 AM",
    lat: 32.961887944780706,
    lng: -117.18944084862015
  },
  {
    ...storeLocations.find((store) => store.id === 3),
    phone: "(760) 487-5810",
    hours: "Mon-Fri: 6:00 AM - 10:00 PM; Sat-Sun: 6:00 AM - 12:00 AM",
    lat: 33.08104889830701,
    lng: -117.23690425033968
  },
  {
    ...storeLocations.find((store) => store.id === 4),
    phone: "(760) 230-1771",
    hours: "Open 24 Hours",
    lat: 33.02728869167148,
    lng: -117.27326686013613
  },
  {
    ...storeLocations.find((store) => store.id === 5),
    phone: "(858) 352-6357",
    hours: "Opening Soon",
    lat: 32.839612385945486,
    lng: -117.27778115583055
  }
];

const zipFallbackCoordinates = {
  "92027": { lat: 33.1339, lng: -117.0411 },
  "92008": { lat: 33.1581, lng: -117.3506 },
  "92130": { lat: 32.95456, lng: -117.23129 }
};

const sanDiegoCountyFallbackPoint = { lat: 32.7157, lng: -117.1611 };
const sanDiegoAreaFallbacks = {
  "san diego": { lat: 32.7157, lng: -117.1611 },
  "chula vista": { lat: 32.6401, lng: -117.0842 },
  "national city": { lat: 32.6781, lng: -117.0992 },
  "imperial beach": { lat: 32.5839, lng: -117.1131 },
  "coronado": { lat: 32.6859, lng: -117.1831 },
  "la jolla": { lat: 32.8328, lng: -117.2713 },
  "del mar": { lat: 32.9595, lng: -117.2653 },
  "encinitas": { lat: 33.0369, lng: -117.2919 },
  "solana beach": { lat: 32.9912, lng: -117.2711 },
  "carlsbad": { lat: 33.1581, lng: -117.3506 },
  "vista": { lat: 33.2000, lng: -117.2425 },
  "san marcos": { lat: 33.1434, lng: -117.1661 },
  "escondido": { lat: 33.1192, lng: -117.0864 },
  "poway": { lat: 32.9628, lng: -117.0359 },
  "santee": { lat: 32.8384, lng: -116.9739 },
  "el cajon": { lat: 32.7948, lng: -116.9625 },
  "la mesa": { lat: 32.7678, lng: -117.0231 },
  "lemon grove": { lat: 32.7425, lng: -117.0314 },
  "oceanside": { lat: 33.1959, lng: -117.3795 }
};

function toRadians(value) {
  return (value * Math.PI) / 180;
}

function distanceMiles(pointA, pointB) {
  const earthRadiusMiles = 3958.8;
  const latDelta = toRadians(pointB.lat - pointA.lat);
  const lngDelta = toRadians(pointB.lng - pointA.lng);
  const lat1 = toRadians(pointA.lat);
  const lat2 = toRadians(pointB.lat);
  const a =
    Math.sin(latDelta / 2) ** 2 +
    Math.cos(lat1) * Math.cos(lat2) * Math.sin(lngDelta / 2) ** 2;
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return earthRadiusMiles * c;
}

function updateMarkers(locations) {
  markers.forEach((marker) => marker.setMap(null));
  markers = locations.map((store) => {
    const cityName = store.name
      .toLowerCase()
      .replace(/\b\w/g, (char) => char.toUpperCase());

    const marker = new window.google.maps.Marker({
      map,
      position: { lat: store.lat, lng: store.lng },
      title: cityName,
      icon: {
        url: markerIcon,
        scaledSize: new window.google.maps.Size(28, 28),
        labelOrigin: new window.google.maps.Point(14, 40)
      },
      label:
        store.address.includes("La Jolla")
          ? {
              text: "El Pueblo Mex",
              color: "#111111",
              fontSize: "11px",
              fontWeight: "700"
            }
          : undefined
    });

    marker.addListener("mouseover", () => {
      hoverOverlay?.setMap(null);
      hoverOverlay = new MarkerHoverOverlay(marker.getPosition(), store);
      hoverOverlay.setMap(map);
    });

    marker.addListener("mouseout", () => {
      hoverOverlay?.setMap(null);
      hoverOverlay = null;
    });

    return marker;
  });
}

function applySearchFromPoint(searchedPoint, queryText) {
  const ranked = storeLocationsWithMeta
    .map((store) => ({
      ...store,
      distance: distanceMiles(searchedPoint, { lat: store.lat, lng: store.lng })
    }))
    .sort((a, b) => a.distance - b.distance);

  displayedLocations.value = ranked;
  updateMarkers(displayedLocations.value);

  const bounds = new window.google.maps.LatLngBounds();
  displayedLocations.value.forEach((store) => {
    bounds.extend({ lat: store.lat, lng: store.lng });
  });
  map.fitBounds(bounds);

  if (window.innerWidth < 900) {
    window.google.maps.event.addListenerOnce(map, "idle", () => {
      map.setZoom(Math.max((map.getZoom() ?? 10) - 1, 6));
    });
  }

  statusMessage.value = queryText
    ? t(`Showing locations near "${queryText}".`, `Mostrando ubicaciones cerca de "${queryText}".`)
    : t("Showing all locations near San Diego County.", "Mostrando todas las ubicaciones cerca del condado de San Diego.");
}

function queryText() {
  const city = String(route.query.city || "").trim();
  const zip = String(route.query.zip || "").trim();
  return [city, zip].filter(Boolean).join(" ").trim();
}

function fallbackPointForQuery(query) {
  const normalized = query.toLowerCase();
  const localMatch = storeLocationsWithMeta.find(
    (store) =>
      store.name.toLowerCase().includes(normalized) ||
      store.address.toLowerCase().includes(normalized)
  );
  if (localMatch) {
    return { lat: localMatch.lat, lng: localMatch.lng };
  }

  const zipOnly = normalized.match(/^\d{5}$/)?.[0];
  if (zipOnly && zipFallbackCoordinates[zipOnly]) {
    return zipFallbackCoordinates[zipOnly];
  }

  const areaKey = Object.keys(sanDiegoAreaFallbacks).find((name) =>
    normalized.includes(name)
  );
  if (areaKey) {
    return sanDiegoAreaFallbacks[areaKey];
  }

  if (zipOnly && /^(919|920|921)\d{2}$/.test(zipOnly)) {
    return sanDiegoCountyFallbackPoint;
  }

  return sanDiegoCountyFallbackPoint;
}

function runSearch() {
  const query = queryText();
  if (!query) {
    applySearchFromPoint(sanDiegoCountyFallbackPoint, "");
    return;
  }

  geocoder.geocode({ address: query }, (results, status) => {
    if (status === "OK" && results?.length) {
      applySearchFromPoint(
        {
          lat: results[0].geometry.location.lat(),
          lng: results[0].geometry.location.lng()
        },
        query
      );
      return;
    }

    applySearchFromPoint(fallbackPointForQuery(query), query);
  });
}

function goToJobs(store) {
  router.push({
    name: "additional-locations",
    query: {
      ...route.query,
      locationId: String(store.id)
    }
  });
}

async function initMap() {
  try {
    const mapsApi = await loadGoogleMaps();
    const libs =
      typeof mapsApi.importLibrary === "function"
        ? await Promise.all([mapsApi.importLibrary("maps"), mapsApi.importLibrary("marker")])
        : [];

    const MapCtor = libs[0]?.Map || window.google?.maps?.Map;
    const GeocoderCtor = window.google?.maps?.Geocoder;
    const MarkerCtor = libs[1]?.Marker || window.google?.maps?.Marker;

    if (typeof MapCtor !== "function" || typeof GeocoderCtor !== "function" || typeof MarkerCtor !== "function") {
      throw new Error("Google Maps did not initialize correctly. Please try again.");
    }

    map = new MapCtor(mapElement.value, {
      center: { lat: 32.98, lng: -117.24 },
      zoom: 10,
      mapTypeControl: false,
      streetViewControl: false
    });
    geocoder = new GeocoderCtor();
    MarkerHoverOverlay = createMarkerHoverOverlayClass();
    runSearch();
  } catch (error) {
    mapError.value = error.message;
  }
}

onMounted(initMap);
</script>

<template>
  <section class="page-card locations-results-page">
    <div class="results-header">
      <h2>{{ t("Location Results", "Resultados de ubicaciones") }}</h2>
      <p class="muted">{{ statusMessage }}</p>
      <div class="actions">
        <button @click="router.push('/location-search')">{{ t("New Search", "Nueva búsqueda") }}</button>
      </div>
      <p v-if="mapError" class="muted">{{ mapError }}</p>
    </div>

    <div class="results-layout">
      <div class="results-map-column">
        <div ref="mapElement" class="map-panel results-map"></div>
      </div>

      <div class="results-list-column">
        <article v-for="store in displayedLocations" :key="store.id" class="location-card">
          <h3>{{ store.displayName || store.name }}</h3>
          <p class="distance-text">{{ store.distance?.toFixed(1) }} {{ t("miles away", "millas de distancia") }}</p>
          <p>{{ store.address }}</p>
          <p>{{ store.phone }}</p>
          <p>{{ store.hours }}</p>
          <div class="actions">
            <button @click="goToJobs(store)">{{ t("Apply Here", "Aplicar aquí") }}</button>
          </div>
        </article>
      </div>
    </div>
  </section>
</template>
