import requests

def get_weather(latitude: float, longitude: float) -> dict:
    """
    Get current weather using Open-Meteo API.
    Returns: {"temperature": float, "rain_chance": int}
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,precipitation_probability"
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        current = data.get("current", {})
        
        return {
            "temperature": round(current.get("temperature_2m", 0)),
            "rain_chance": current.get("precipitation_probability", 0)
        }
    
    except Exception as e:
        print(f"Weather API error: {e}")
        return {"temperature": 0, "rain_chance": 0, "error": str(e)}

