#!/usr/bin/env python3
"""
Weather App - Fetch live weather data from OpenWeatherMap API
Demonstrates: API consumption, environment variables, HTTP requests
"""

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"


def get_weather(city: str, units: str = "metric") -> dict:
    """
    Fetch weather data for a city.

    Args:
        city: City name (e.g., "London", "New York")
        units: "metric" for Celsius, "imperial" for Fahrenheit

    Returns:
        Dictionary with weather data or error message
    """
    if not API_KEY:
        return {"error": "API key not found. Please check your .env file."}

    params = {
        "q": city,
        "appid": API_KEY,
        "units": units
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()  # Raise error for bad status codes
        return response.json()

    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            return {"error": "Invalid API key. Please check your .env file."}
        elif response.status_code == 404:
            return {"error": f"City '{city}' not found. Please check spelling."}
        else:
            return {"error": f"HTTP Error: {e}"}

    except requests.exceptions.ConnectionError:
        return {"error": "Connection error. Check your internet connection."}

    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Try again later."}

    except Exception as e:
        return {"error": f"Unexpected error: {e}"}


def display_weather(data: dict, units: str) -> None:
    """Display weather data in a formatted way."""
    if "error" in data:
        print(f"\n✗ Error: {data['error']}\n")
        return

    # Extract relevant data
    city = data["name"]
    country = data["sys"]["country"]
    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    temp_min = data["main"]["temp_min"]
    temp_max = data["main"]["temp_max"]
    humidity = data["main"]["humidity"]
    pressure = data["main"]["pressure"]
    description = data["weather"][0]["description"].capitalize()
    wind_speed = data["wind"]["speed"]
    clouds = data["clouds"]["all"]

    # Determine temperature unit symbol
    temp_symbol = "°C" if units == "metric" else "°F"
    wind_unit = "m/s" if units == "metric" else "mph"

    # Get sunrise/sunset times
    sunrise = datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M")
    sunset = datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")

    # Display formatted output
    print("\n" + "="*60)
    print(f"WEATHER IN {city.upper()}, {country}")
    print("="*60)
    print(f"🌡️  Temperature:    {temp}{temp_symbol} (Feels like: {feels_like}{temp_symbol})")
    print(f"📊 Range:          {temp_min}{temp_symbol} - {temp_max}{temp_symbol}")
    print(f"☁️  Conditions:     {description}")
    print(f"💧 Humidity:       {humidity}%")
    print(f"🌊 Pressure:       {pressure} hPa")
    print(f"💨 Wind Speed:     {wind_speed} {wind_unit}")
    print(f"☁️  Cloudiness:     {clouds}%")
    print(f"🌅 Sunrise:        {sunrise}")
    print(f"🌇 Sunset:         {sunset}")
    print("="*60 + "\n")


def get_weather_for_multiple_cities(cities: list, units: str = "metric") -> None:
    """Fetch and display weather for multiple cities."""
    print(f"\nFetching weather for {len(cities)} cities...\n")

    for city in cities:
        data = get_weather(city, units)
        display_weather(data, units)


def main():
    """Main menu loop."""
    print("="*60)
    print("WEATHER APP - Live Weather Data")
    print("="*60)

    if not API_KEY:
        print("\n⚠️  WARNING: No API key found!")
        print("\nTo use this app:")
        print("1. Get a free API key from: https://openweathermap.org/api")
        print("2. Create a .env file in this directory")
        print("3. Add this line: OPENWEATHER_API_KEY=your_key_here")
        print("\n" + "="*60 + "\n")
        return

    while True:
        print("\n1. Get Weather for a City")
        print("2. Compare Multiple Cities")
        print("3. Change Units (Current: Celsius)")
        print("4. Exit")

        choice = input("\nChoose an option (1-4): ").strip()

        if choice == '1':
            city = input("Enter city name: ").strip()
            if city:
                data = get_weather(city)
                display_weather(data, "metric")

        elif choice == '2':
            cities_input = input("Enter cities (comma-separated): ").strip()
            cities = [city.strip() for city in cities_input.split(",") if city.strip()]
            if cities:
                get_weather_for_multiple_cities(cities)

        elif choice == '3':
            print("\nUnit selection:")
            print("1. Celsius (metric)")
            print("2. Fahrenheit (imperial)")
            unit_choice = input("Choose (1-2): ").strip()
            units = "metric" if unit_choice == "1" else "imperial"
            print(f"✓ Units set to {'Celsius' if units == 'metric' else 'Fahrenheit'}")

        elif choice == '4':
            print("Goodbye!")
            break

        else:
            print("✗ Invalid choice. Please choose 1-4.")


if __name__ == "__main__":
    main()
