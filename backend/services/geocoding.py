"""City -> (lat, lon). Built-in table first (no network), OpenStreetMap Nominatim as fallback."""
import requests
from flask import current_app

KNOWN = {
    "tunis": (36.8065, 10.1815, "Tunisia"), "ariana": (36.8665, 10.1647, "Tunisia"),
    "sfax": (34.7406, 10.7603, "Tunisia"), "sousse": (35.8256, 10.6084, "Tunisia"),
    "paris": (48.8566, 2.3522, "France"), "lyon": (45.764, 4.8357, "France"),
    "montreal": (45.5019, -73.5674, "Canada"), "toronto": (43.6532, -79.3832, "Canada"),
    "berlin": (52.52, 13.405, "Germany"), "munich": (48.1351, 11.582, "Germany"),
    "dubai": (25.2048, 55.2708, "United Arab Emirates"), "london": (51.5072, -0.1276, "United Kingdom"),
    "casablanca": (33.5731, -7.5898, "Morocco"), "cairo": (30.0444, 31.2357, "Egypt"),
    "new york": (40.7128, -74.006, "United States"), "san francisco": (37.7749, -122.4194, "United States"),
    "madrid": (40.4168, -3.7038, "Spain"), "amsterdam": (52.3676, 4.9041, "Netherlands"),
}


def geocode(city: str):
    """Return (lat, lon, country) or None. Called only when a profile's city changes."""
    if not city:
        return None
    known = KNOWN.get(city.strip().lower())
    if known:
        return known
    if not current_app.config.get("GEOCODING_ENABLED"):
        return None
    try:   # Nominatim policy: identify the app, max 1 request/second -> we call it once per city change
        r = requests.get("https://nominatim.openstreetmap.org/search",
                         params={"q": city, "format": "json", "limit": 1, "addressdetails": 1},
                         headers={"User-Agent": "Nestwork/1.0 (student project)"}, timeout=4)
        data = r.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"]), data[0].get("address", {}).get("country")
    except Exception:   # the map is a nice-to-have: never fail a profile update because of it
        current_app.logger.warning("geocoding failed for %s", city)
    return None
