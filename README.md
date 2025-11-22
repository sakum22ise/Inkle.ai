#  Multi-Agent Tourism System

AI-powered simple travel planning assistant using with real-time weather and tourist attraction information.

##  Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup API Key
Create `.env` file:
```
GEMINI_API_KEY=your_api_key_here
```
Get your key from: https://aistudio.google.com/app/api-keys

### 3. Run Application

**Web Interface (Recommended):**
```bash
streamlit run app.py
```
Opens at: http://localhost:8501

**CLI Interface:**
```bash
python main.py
```


##  Example Queries

**Example 1:**
- Input: "I'm going to go to Bangalore, let's plan my trip."
- Output: List of 5 tourist attractions

**Example 2:**
- Input: "I'm going to go to Bangalore, what is the temperature there?"
- Output: Current temperature and rain probability

**Example 3:**
- Input: "I'm going to go to Bangalore, what is the temperature there? And what are the places I can visit?"
- Output: Weather information followed by list of places

##  Architecture

**Multi-Agent System**:

-  **Parent Agent**: Gemini 2.5 Flash (orchestrates all agents)
-  **Geocoding Agent**: Nominatim API (place → coordinates)
-  **Weather Agent**: Open-Meteo API (real-time weather)
-  **Places Agent**: Overpass API (tourist attractions)

## Project Structure

```
├── app.py                  # Streamlit web interface
├── main.py                 # CLI interface
├── tools/
│   ├── geocoding.py       # Nominatim wrapper
│   ├── weather.py         # Open-Meteo wrapper
│   └── places.py          # Overpass wrapper
├── requirements.txt
└── .env                   # API keys 
```


