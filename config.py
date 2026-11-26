import os # to get environment variables
from dotenv import load_dotenv # To load Environment variables

load_dotenv()

GOOGLE_API_KEY= os.getenv("GOOGLE_API_KEY")
WEATHER_API_KEY= os.getenv("WEATHER_API_KEY")

# Checks for both gemini and weather api keys

if not GOOGLE_API_KEY:
    raise ValueError("Gemini API key is missing")

if not WEATHER_API_KEY:
    raise ValueError("Weather API key is missing")
