import requests
import os
from langchain_core.tools import Tool
from dotenv import load_dotenv

load_dotenv()

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

def get_weather(city: str) -> str:
    """Fetch current weather for a given city using OpenWeatherMap API."""
    if not WEATHER_API_KEY:
        return "Weather API key not configured."

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "main" not in data or "weather" not in data:
            return f"Unexpected response format: {data}"

        temp = data["main"]["temp"]
        condition = data["weather"][0]["description"]
        return f"Current weather in {city.title()}: {temp}°C, {condition}"
    except Exception as e:
        return f"Could not fetch weather for {city}. Error: {str(e)}"

# Wrap as a LangChain Tool
weather_tool = Tool(
    name="weather_tool",
    func=get_weather,
    description="Get current weather for a given city using OpenWeatherMap."
)
