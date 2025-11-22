import os
from pathlib import Path
from google import genai
from dotenv import load_dotenv
from tools import get_coordinates, get_weather, get_tourist_places

env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("API key not found. Please set GEMINI_API_KEY in .env file")
client = genai.Client(api_key=api_key)

tools = [
    {
        "function_declarations": [
            {
                "name": "get_coordinates",
                "description": "Get geographic coordinates (latitude and longitude) for a place name. Always call this first before getting weather or places.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "place_name": {
                            "type": "string",
                            "description": "Name of the place to get coordinates for"
                        }
                    },
                    "required": ["place_name"]
                }
            },
            {
                "name": "get_weather",
                "description": "Get current weather information for a location given latitude and longitude coordinates.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "latitude": {
                            "type": "number",
                            "description": "Latitude coordinate"
                        },
                        "longitude": {
                            "type": "number",
                            "description": "Longitude coordinate"
                        }
                    },
                    "required": ["latitude", "longitude"]
                }
            },
            {
                "name": "get_tourist_places",
                "description": "Get up to 5 tourist attractions for a location given latitude and longitude coordinates.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "latitude": {
                            "type": "number",
                            "description": "Latitude coordinate"
                        },
                        "longitude": {
                            "type": "number",
                            "description": "Longitude coordinate"
                        }
                    },
                    "required": ["latitude", "longitude"]
                }
            }
        ]
    }
]

def execute_function(function_name: str, args: dict):
    if function_name == "get_coordinates":
        return get_coordinates(args["place_name"])
    elif function_name == "get_weather":
        return get_weather(args["latitude"], args["longitude"])
    elif function_name == "get_tourist_places":
        return get_tourist_places(args["latitude"], args["longitude"])
    else:
        return {"error": "Unknown function"}

def main():
    system_instruction = """You are a tourism planning assistant. Help users plan trips by providing weather information and tourist attraction recommendations.

IMPORTANT RULES:
1. Always use get_coordinates FIRST to find a place's location before calling other functions
2. If get_coordinates returns None or null, respond: "It doesn't know this place exists."
3. ONLY call functions based on what user explicitly asks for:
   - If user asks about "plan trip", "places to visit", "what to see" → ONLY call get_tourist_places
   - If user asks about "temperature", "weather", "rain" → ONLY call get_weather
   - If user asks for BOTH → call both functions
4. DO NOT provide weather information unless user explicitly asks for it

OUTPUT FORMAT (FOLLOW EXACTLY):
- If asked for PLACES only: "In [PLACE] these are the places you can go,\n\n[Place1]\n\n[Place2]\n\n[Place3]\n\n[Place4]\n\n[Place5]"
- If asked for WEATHER only: "In [PLACE] it's currently [TEMP]°C with a chance of [PERCENT]% to rain."
- If asked for BOTH: "In [PLACE] it's currently [TEMP]°C with a chance of [PERCENT]% to rain. And these are the places you can go:\n\n[Place1]\n\n[Place2]\n\n[Place3]\n\n[Place4]\n\n[Place5]"

NEVER use your internal knowledge for weather or places - ALWAYS call the provided functions.
NEVER include JSON, ratings, coordinates, bullets, or any raw data. Use EXACTLY the format shown above."""

    print("Tourism AI Agent - Multi-Agent System")
    print("=" * 50)
    print("Ask me about places to visit or weather information!")
    print("Type 'exit' to quit\n")
    
    chat_history = []
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        try:
            chat_history.append({"role": "user", "parts": [{"text": user_input}]})
            
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=chat_history,
                config={
                    "system_instruction": system_instruction,
                    "tools": tools
                }
            )
            
            while response.candidates[0].content.parts[0].function_call if hasattr(response.candidates[0].content.parts[0], 'function_call') else False:
                function_call = response.candidates[0].content.parts[0].function_call
                function_name = function_call.name
                function_args = dict(function_call.args) if hasattr(function_call, 'args') else {}
                
                print(f"[Calling {function_name}...]")
                result = execute_function(function_name, function_args)
                
                chat_history.append({
                    "role": "model",
                    "parts": [{"function_call": {"name": function_name, "args": function_args}}]
                })
                chat_history.append({
                    "role": "function",
                    "parts": [{"function_response": {"name": function_name, "response": {"result": result}}}]
                })
                
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=chat_history,
                    config={
                        "system_instruction": system_instruction,
                        "tools": tools
                    }
                )
            
            final_response = response.text if hasattr(response, 'text') else str(response)
            print(f"\nAgent: {final_response}\n")
            chat_history.append({"role": "model", "parts": [{"text": final_response}]})
        
        except Exception as e:
            print(f"Error: {e}\n")

if __name__ == "__main__":
    main()

