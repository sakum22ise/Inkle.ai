import requests
from typing import Optional

def get_coordinates(place_name: str) -> Optional[dict]:
    """
    Get latitude and longitude for a place using Nominatim API.
    Returns: {"lat": float, "lon": float, "display_name": str} or None if not found
    """
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q": place_name,
            "format": "json",
            "limit": 1
        }
        headers = {
            "User-Agent": "TourismAgent/1.0"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if not data:
            return None
        
        result = data[0]
        return {
            "lat": float(result["lat"]),
            "lon": float(result["lon"]),
            "display_name": result.get("display_name", place_name)
        }
    
    except Exception as e:
        print(f"Geocoding error: {e}")
        return None

