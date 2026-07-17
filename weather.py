import argparse
import json
import sys
import urllib.request
import urllib.error
from datetime import datetime


GEO_API = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API = "https://api.open-meteo.com/v1/forecast"


def geocode(city: str, count: int = 5) -> list[dict]:
    params = f"?name={urllib.request.quote(city)}&count={count}&language=en&format=json"
    url = GEO_API + params
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read())
    except urllib.error.URLError as e:
        print(f"Error: Could not reach geocoding service — {e}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print("Error: Invalid response from geocoding service", file=sys.stderr)
        sys.exit(1)

    results = data.get("results", [])
    if not results:
        print(f"Error: No location found for '{city}'", file=sys.stderr)
        sys.exit(1)
    return results


def get_weather(lat: float, lon: float) -> dict:
    params = (
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        f"weather_code,wind_speed_10m,pressure_msl"
        f"&timezone=auto"
        f"&forecast_days=1"
    )
    url = WEATHER_API + params
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.loads(resp.read())
    except urllib.error.URLError as e:
        print(f"Error: Could not reach weather service — {e}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print("Error: Invalid response from weather service", file=sys.stderr)
        sys.exit(1)


WMO_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    56: "Light freezing drizzle", 57: "Dense freezing drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Heavy freezing rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    85: "Slight snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}


def describe_weather(code: int) -> str:
    return WMO_CODES.get(code, f"Unknown ({code})")


def display_weather(city: str, country: str, weather: dict) -> None:
    current = weather.get("current", {})
    units = weather.get("current_units", {})

    temp = current.get("temperature_2m")
    feels_like = current.get("apparent_temperature")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    pressure = current.get("pressure_msl")
    wmo_code = current.get("weather_code")

    line = "─" * 48

    print()
    print(f"  🌤  Weather for {city}, {country}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"  {line}")
    if temp is not None:
        unit = units.get("temperature_2m", "°C")
        print(f"  🌡  Temperature:      {temp}{unit}")
    if feels_like is not None:
        unit = units.get("apparent_temperature", "°C")
        print(f"  🤔  Feels like:       {feels_like}{unit}")
    if wmo_code is not None:
        print(f"  ☁️   Condition:        {describe_weather(wmo_code)}")
    if humidity is not None:
        unit = units.get("relative_humidity_2m", "%")
        print(f"  💧  Humidity:         {humidity}{unit}")
    if wind is not None:
        unit = units.get("wind_speed_10m", "km/h")
        print(f"  💨  Wind Speed:       {wind} {unit}")
    if pressure is not None:
        unit = units.get("pressure_msl", "hPa")
        print(f"  🌀  Pressure:         {pressure} {unit}")
    print(f"  {line}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Check the weather for any city from the terminal."
    )
    parser.add_argument("city", nargs="+", help="City name (e.g. London, Tokyo)")
    parser.add_argument(
        "-i", "--interactive", action="store_true",
        help="Pick from multiple matching locations interactively"
    )
    args = parser.parse_args()

    city_query = " ".join(args.city)
    locations = geocode(city_query)

    if len(locations) > 1 and args.interactive:
        print(f"\nMultiple locations found for '{city_query}':\n")
        for i, loc in enumerate(locations, 1):
            name = loc.get("name", "?")
            country = loc.get("country", "?")
            admin = loc.get("admin1", "")
            extra = f", {admin}" if admin else ""
            print(f"  [{i}] {name}{extra}, {country}")
        print()
        try:
            choice = int(input("Select a location [1-{}]: ".format(len(locations))))
        except (ValueError, EOFError):
            print("Invalid choice.", file=sys.stderr)
            sys.exit(1)
        if choice < 1 or choice > len(locations):
            print("Choice out of range.", file=sys.stderr)
            sys.exit(1)
        loc = locations[choice - 1]
    else:
        loc = locations[0]

    lat = loc["latitude"]
    lon = loc["longitude"]
    name = loc.get("name", city_query)
    country = loc.get("country", "")

    weather = get_weather(lat, lon)
    display_weather(name, country, weather)


if __name__ == "__main__":
    main()
