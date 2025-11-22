import os
from pathlib import Path
import streamlit as st
from google import genai
from dotenv import load_dotenv
from tools import get_coordinates, get_weather, get_tourist_places

env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.error("API key not found. Please set GEMINI_API_KEY in .env file")
    st.stop()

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

st.set_page_config(page_title="Tourism AI Agent", page_icon="🌍")

st.title("Simple Tourism AI Assistant")
st.caption("Ask me about weather and tourist attractions around the world")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat" not in st.session_state:
    st.session_state.system_instruction = """You are a tourism planning assistant. Help users plan trips by providing weather information and tourist attraction recommendations.

IMPORTANT RULES:
1. Always use get_coordinates FIRST to find a place's location before calling other functions
2. If get_coordinates returns None or null, respond: "This place does not exist."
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
    st.session_state.chat_history = []

with st.sidebar:
    st.title("Examples")
    st.caption("Click to try:")
    
    if st.button(" Plan trip to Bangalore", use_container_width=True):
        st.session_state.example = "I’m going to go to Bangalore, let’s plan my trip."
    if st.button(" Weather in Bangalore", use_container_width=True):
        st.session_state.example = "I’m going to go to Bangalore, what is the temperature there"
    if st.button(" Bangalore Trip Plan", use_container_width=True):
        st.session_state.example = "I’m going to go to Bangalore, what is the temperature there? And what are the places I can visit?"
    
    st.divider()
    
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()
    
    st.divider()
    st.markdown("### Multi-Agent System")
    st.caption("Powered by:")
    st.markdown("- Tourism AI Agent (Parent)")
    st.markdown("- Weather Agent")
    st.markdown("- Places Agent")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Ask me about any destination...")

if "example" in st.session_state:
    user_input = st.session_state.example
    del st.session_state.example

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.chat_message("assistant"):
        with st.spinner("Searching..."):
            try:
                st.session_state.chat_history.append({"role": "user", "parts": [{"text": user_input}]})
                
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=st.session_state.chat_history,
                    config={
                        "system_instruction": st.session_state.system_instruction,
                        "tools": tools
                    }
                )
                
                while response.candidates[0].content.parts[0].function_call if hasattr(response.candidates[0].content.parts[0], 'function_call') else False:
                    function_call = response.candidates[0].content.parts[0].function_call
                    function_name = function_call.name
                    function_args = dict(function_call.args) if hasattr(function_call, 'args') else {}
                    
                    result = execute_function(function_name, function_args)
                    
                    st.session_state.chat_history.append({
                        "role": "model",
                        "parts": [{"function_call": {"name": function_name, "args": function_args}}]
                    })
                    st.session_state.chat_history.append({
                        "role": "function",
                        "parts": [{"function_response": {"name": function_name, "response": {"result": result}}}]
                    })
                    
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=st.session_state.chat_history,
                        config={
                            "system_instruction": st.session_state.system_instruction,
                            "tools": tools
                        }
                    )
                
                final_response = response.text if hasattr(response, 'text') else str(response)
                
                import re
                final_response = re.sub(r',\s*\{[^}]*"name"[^}]*\}', '', final_response)
                final_response = re.sub(r'\{[^}]*"name"[^}]*\}', '', final_response)
                final_response = re.sub(r'\[?\{[^}]*"get_[^}]*"[^}]*\}\]?', '', final_response)
                final_response = re.sub(r'^\s*,\s*', '', final_response)
                final_response = re.sub(r'\}\}+', '', final_response)
                final_response = re.sub(r'\]\s*The', 'The', final_response)
                final_response = final_response.strip()
                
                if final_response:
                    st.markdown(final_response)
                    st.session_state.messages.append({"role": "assistant", "content": final_response})
                    st.session_state.chat_history.append({"role": "model", "parts": [{"text": final_response}]})
            
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

