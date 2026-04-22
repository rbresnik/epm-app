let mapsApiPromise;

export function loadGoogleMaps() {
  if (window.google?.maps) {
    return Promise.resolve(window.google.maps);
  }

  if (mapsApiPromise) {
    return mapsApiPromise;
  }

  const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY;
  if (!apiKey) {
    return Promise.reject(
      new Error("Missing VITE_GOOGLE_MAPS_API_KEY in frontend/.env")
    );
  }

  mapsApiPromise = new Promise((resolve, reject) => {
    function finalizeIfReady() {
      if (window.google?.maps) {
        resolve(window.google.maps);
        return true;
      }
      return false;
    }

    const existing = document.getElementById("google-maps-sdk");
    if (existing) {
      if (finalizeIfReady()) {
        return;
      }
      existing.addEventListener("load", () => resolve(window.google.maps), { once: true });
      existing.addEventListener("error", () => reject(new Error("Failed to load Google Maps")), {
        once: true
      });
      return;
    }

    const callbackName = "__googleMapsOnLoad";
    window[callbackName] = () => {
      if (!finalizeIfReady()) {
        reject(new Error("Google Maps loaded but API was not ready"));
      }
    };

    const script = document.createElement("script");
    script.id = "google-maps-sdk";
    script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}&libraries=maps,marker&v=weekly&loading=async&callback=${callbackName}`;
    script.async = true;
    script.defer = true;
    script.onerror = () => reject(new Error("Failed to load Google Maps"));
    document.head.appendChild(script);
  });

  mapsApiPromise = mapsApiPromise.catch((error) => {
    mapsApiPromise = undefined;
    throw error;
  });

  return mapsApiPromise;
}

