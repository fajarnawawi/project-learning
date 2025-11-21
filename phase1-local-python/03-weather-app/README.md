# Project 3: Weather App

## Overview
A command-line weather application that fetches live data from OpenWeatherMap API, demonstrating API consumption and environment variable management.

## What You'll Learn
- **HTTP Requests**: Using the `requests` library to fetch data from APIs
- **Environment Variables**: Securely storing API keys using `.env` files
- **JSON Parsing**: Extracting specific data from API responses
- **Error Handling**: Gracefully handling network errors and invalid input

## The Hard Part
**Challenge**: Hiding your API key so you don't accidentally share it on GitHub.

**Solution**: We use a `.env` file (which is git-ignored) and the `python-dotenv` library to load secrets. Never hardcode API keys in your code!

## Setup

### 1. Install Dependencies
```bash
cd phase1-local-python/03-weather-app
pip install -r requirements.txt
```

### 2. Get API Key
1. Go to https://openweathermap.org/api
2. Sign up for a free account
3. Navigate to "API keys" section
4. Copy your API key

### 3. Configure Environment
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API key
# OPENWEATHER_API_KEY=your_actual_key_here
```

### 4. Add .env to .gitignore
```bash
echo ".env" >> .gitignore
```

This ensures your API key is never committed to version control.

## Usage

### Single City Weather
```bash
python weather_app.py
# Choose option 1
# Enter city: London
```

### Compare Multiple Cities
```bash
# Choose option 2
# Enter cities: Tokyo, New York, Paris
```

### Change Temperature Units
```bash
# Choose option 3
# Select Celsius or Fahrenheit
```

## How It Works

### API Request Flow
```
1. Load API key from .env file
2. Build request URL with parameters:
   - q: city name
   - appid: your API key
   - units: metric or imperial
3. Send GET request to OpenWeatherMap
4. Parse JSON response
5. Extract relevant fields (temp, humidity, etc.)
6. Display formatted output
```

### Sample API Response
```json
{
  "main": {
    "temp": 15.5,
    "feels_like": 14.2,
    "humidity": 72
  },
  "weather": [
    {
      "description": "partly cloudy"
    }
  ],
  "wind": {
    "speed": 3.5
  }
}
```

### Environment Variable Loading
```python
from dotenv import load_dotenv
load_dotenv()  # Reads .env file
API_KEY = os.getenv("OPENWEATHER_API_KEY")  # Accesses variable
```

## Challenges to Try

1. **5-Day Forecast**: Use the `/forecast` endpoint instead of `/weather`
2. **Weather Alerts**: Display severe weather warnings if available
3. **Historical Data**: Store daily weather and show trends over time
4. **Location Auto-Detection**: Use IP geolocation to auto-detect user's city
5. **Weather Icons**: Use emoji or ASCII art to visualize conditions

## Common Pitfalls

1. **401 Unauthorized**: Invalid API key - double-check your `.env` file
2. **404 Not Found**: Misspelled city name - try "New York" not "NewYork"
3. **Module Not Found**: Forgot to run `pip install -r requirements.txt`
4. **API Key in Git**: NEVER commit `.env` - always use `.gitignore`
5. **Rate Limiting**: Free tier allows 60 calls/minute - don't spam requests

## API Endpoints

### Current Weather
```
http://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}
```

### 5-Day Forecast
```
http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={key}
```

### By Coordinates
```
http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={key}
```

## Security Best Practices

1. **Never Hardcode Keys**: Always use environment variables
2. **Use .gitignore**: Prevent committing sensitive files
3. **Rotate Keys**: If exposed, regenerate immediately on OpenWeatherMap
4. **Limit Scope**: Use API keys with minimal required permissions

## Testing Without API Key

For testing purposes, you can mock the response:
```python
# Add this function for offline testing
def get_mock_weather():
    return {
        "name": "Test City",
        "main": {"temp": 20, "humidity": 65},
        "weather": [{"description": "sunny"}]
    }
```

## Next Steps

- Build a GUI version using `tkinter` or `PyQt`
- Create a Flask web app to serve weather data
- Add weather data visualization using `matplotlib`
- Integrate with other APIs (air quality, UV index)
