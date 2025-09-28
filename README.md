# Weather App

Simple weather dashboard built with FastAPI. Shows current weather data for any city.

## What it does

- Web interface to check weather for cities
- Simple REST API for weather data
- Basic caching (5 min) to avoid hitting the API too much
- Works with OpenWeatherMap API

## Setup

1. Install dependencies:
```bash
pip install fastapi uvicorn httpx python-dotenv
```

2. Get an API key from [OpenWeatherMap](https://openweathermap.org/api) (free)

3. Create a `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

4. Add your API key to `.env`:
```
WEATHER_API_KEY=your_actual_api_key_here
```

5. Run it:
```bash
python script.py
```

6. Open http://localhost:8080

## API Usage

```bash
# Get weather for a city
curl http://localhost:8080/weather/Berlin

# Health check
curl http://localhost:8080/health
```

Response:
```json
{
  "city": "Berlin",
  "temperature": 18.5,
  "feels_like": 17.2,
  "humidity": 65,
  "description": "Partly cloudy"
}
```

## Demo Mode

Works without API key for testing - just returns sample data for any city name.

## Error Handling

Added better error handling for common issues:
- Input validation (empty/too long city names)
- Network timeouts (10s limit)
- API rate limits and invalid keys
- Malformed responses
- Basic logging to see what's happening

## Why I built this

Wanted to learn FastAPI and needed a simple project to practice async programming and API integration. Kept it minimal but functional.

## Todo

- [x] ~~Move API key to environment variable~~ - Now using .env file with python-dotenv
- [x] ~~Error handling could be better~~ - Added proper timeouts, validation, and logging
- [ ] Add some tests
- [ ] Maybe use Redis for caching instead of in-memory
- [ ] Store favorite cities (probably need a simple database)
- [ ] Docker container for easier deployment
- [ ] Rate limiting so people can't spam the API

## Frontend Todo (nice to have)

- [ ] Make it actually responsive on mobile - CSS is pretty basic right now
- [ ] Dark mode toggle - everyone expects that these days
- [ ] Weather icons instead of just text descriptions
- [ ] Loading spinner when fetching weather data
- [ ] Auto-complete for city names

## Tech Stack

- FastAPI for the API
- Basic HTML/JS for frontend
- httpx for HTTP requests
- In-memory caching

Pretty straightforward stuff.

---

Feel free to fork and improve it.