"""
Weather Tool — Real-time weather retrieval via OpenWeatherMap.

Returns richly structured weather data formatted as clean markdown
with emoji indicators for at-a-glance readability.
"""

import os
import logging
from datetime import datetime, timezone

import requests
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# Map OpenWeatherMap condition codes to emoji
_WEATHER_EMOJI = {
    "clear sky": "☀️",
    "few clouds": "🌤️",
    "scattered clouds": "⛅",
    "broken clouds": "🌥️",
    "overcast clouds": "☁️",
    "light rain": "🌦️",
    "moderate rain": "🌧️",
    "heavy intensity rain": "🌧️",
    "thunderstorm": "⛈️",
    "snow": "🌨️",
    "mist": "🌫️",
    "haze": "🌫️",
    "fog": "🌫️",
    "drizzle": "🌦️",
}

REQUEST_TIMEOUT = 10  # seconds


def _emoji_for(description: str) -> str:
    """Return the best-matching weather emoji for a description string."""
    desc = description.lower()
    for key, emoji in _WEATHER_EMOJI.items():
        if key in desc:
            return emoji
    return "🌡️"


def _unix_to_local(ts: int, tz_offset: int) -> str:
    """Convert a UNIX timestamp to a readable local time string."""
    utc_time = datetime.fromtimestamp(ts, tz=timezone.utc)
    local_seconds = ts + tz_offset
    local_time = datetime.fromtimestamp(local_seconds, tz=timezone.utc)
    return local_time.strftime("%I:%M %p")


@tool
def get_weather(location: str) -> str:
    """Get the current weather forecast for a specified city or location.

    Returns detailed weather information including temperature, humidity,
    wind speed, feels-like temperature, and sunrise/sunset times.
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        return "⚠️ Weather service is not configured (missing API key)."

    try:
        # --- Current Weather ---
        url = (
            f"http://api.openweathermap.org/data/2.5/weather"
            f"?q={location}&appid={api_key}&units=metric"
        )
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        data = resp.json()

        if data.get("cod") != 200:
            return f"⚠️ Could not find weather for \"{location}\": {data.get('message', 'unknown error')}."

        # Extract fields
        main = data["main"]
        wind = data["wind"]
        weather = data["weather"][0]
        sys_info = data.get("sys", {})
        tz_offset = data.get("timezone", 0)

        temp = main["temp"]
        feels_like = main["feels_like"]
        humidity = main["humidity"]
        pressure = main["pressure"]
        description = weather["description"].title()
        emoji = _emoji_for(weather["description"])
        wind_speed = wind["speed"]
        wind_deg = wind.get("deg", 0)
        visibility = data.get("visibility", "N/A")
        clouds = data.get("clouds", {}).get("all", "N/A")

        sunrise = _unix_to_local(sys_info["sunrise"], tz_offset) if "sunrise" in sys_info else "N/A"
        sunset = _unix_to_local(sys_info["sunset"], tz_offset) if "sunset" in sys_info else "N/A"

        country = sys_info.get("country", "")
        display_name = f"{data.get('name', location)}, {country}".strip(", ")

        report = (
            f"## {emoji} Current Weather in {display_name}\n\n"
            f"| Metric | Value |\n"
            f"|--------|-------|\n"
            f"| **Condition** | {emoji} {description} |\n"
            f"| **Temperature** | {temp}°C |\n"
            f"| **Feels Like** | {feels_like}°C |\n"
            f"| **Humidity** | {humidity}% |\n"
            f"| **Wind** | {wind_speed} m/s |\n"
            f"| **Pressure** | {pressure} hPa |\n"
            f"| **Cloud Cover** | {clouds}% |\n"
            f"| **Visibility** | {visibility / 1000 if isinstance(visibility, (int, float)) else visibility} km |\n"
            f"| **Sunrise** | 🌅 {sunrise} |\n"
            f"| **Sunset** | 🌇 {sunset} |\n"
        )

        logger.info("Weather fetched for %s: %.1f°C, %s", display_name, temp, description)
        return report

    except requests.Timeout:
        return "⚠️ Weather service timed out. Please try again in a moment."
    except requests.ConnectionError:
        return "⚠️ Unable to reach the weather service. Check your connection."
    except Exception as e:
        logger.exception("Weather tool error for %s", location)
        return f"⚠️ An unexpected error occurred while fetching weather data."