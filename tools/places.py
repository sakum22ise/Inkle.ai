import requests

def get_tourist_places(latitude: float, longitude: float, limit: int = 5) -> list:
    """
    Get tourist attractions using Overpass API.
    Returns: List of up to 5 place names
    """
    try:
        url = "https://overpass-api.de/api/interpreter"
        
        query = f"""
        [out:json];
        (
          node["tourism"](around:5000,{latitude},{longitude});
          way["tourism"](around:5000,{latitude},{longitude});
        );
        out body {limit * 3};
        """
        
        response = requests.post(url, data={"data": query}, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        elements = data.get("elements", [])
        
        places = []
        seen_names = set()
        
        for element in elements:
            tags = element.get("tags", {})
            name = tags.get("name")
            
            if name and name not in seen_names:
                places.append(name)
                seen_names.add(name)
                
                if len(places) >= limit:
                    break
        
        return places
    
    except Exception as e:
        print(f"Places API error: {e}")
        return []

