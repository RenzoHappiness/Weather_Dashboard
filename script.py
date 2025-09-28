from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import httpx
import asyncio
from datetime import datetime
import os
import logging
from dotenv import load_dotenv

# load environment variables
load_dotenv()

# basic logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# get API key from environment
API_KEY = os.getenv("WEATHER_API_KEY", "YOUR_OPENWEATHER_API_KEY")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

# quick cache - replace with redis if this gets bigger
cache = {}

@app.get("/")
async def dashboard():
    html = """
<!DOCTYPE html>
<html>
<head>
    <title>Weather App</title>
    <style>
        body { font-family: Arial; margin: 20px; }
        .card { 
            border: 1px solid #ccc; 
            padding: 15px; 
            margin: 10px 0; 
            border-radius: 5px;
        }
        input { padding: 8px; margin: 5px; }
        button { padding: 8px 15px; background: #0066cc; color: white; border: none; }
    </style>
</head>
<body>
    <h1>Weather Check</h1>
    
    <div>
        <input type="text" id="city" placeholder="Enter city name">
        <button onclick="getWeather()">Get Weather</button>
    </div>
    
    <div id="result"></div>

    <script>
        async function getWeather() {
            const city = document.getElementById('city').value;
            if (!city) return;
            
            const response = await fetch(`/weather/${city}`);
            const data = await response.json();
            
            if (response.ok) {
                document.getElementById('result').innerHTML = `
                    <div class="card">
                        <h3>${data.city}</h3>
                        <p>Temperature: ${data.temperature}°C</p>
                        <p>Feels like: ${data.feels_like}°C</p>
                        <p>Humidity: ${data.humidity}%</p>
                        <p>${data.description}</p>
                    </div>
                `;
            } else {
                document.getElementById('result').innerHTML = 
                    `<p style="color: red;">Error: ${data.detail}</p>`;
            }
        }
    </script>
</body>
</html>
    """
    return HTMLResponse(html)

@app.get("/weather/{city}")
async def get_weather_data(city: str):
    # basic input validation
    if not city or len(city.strip()) == 0:
        raise HTTPException(status_code=400, detail="City name cannot be empty")
    
    if len(city) > 100:  # prevent abuse
        raise HTTPException(status_code=400, detail="City name too long")
    
    city_clean = city.strip()
    
    # check cache first
    if city_clean.lower() in cache:
        cached = cache[city_clean.lower()]
        # cache for 5 minutes
        if (datetime.now() - cached['time']).seconds < 300:
            logger.info(f"Cache hit for {city_clean}")
            return cached['data']
    
    # fallback for demo without api key
    if API_KEY == "YOUR_OPENWEATHER_API_KEY":
        logger.info(f"Demo mode for {city_clean}")
        # just some test data
        demo_data = {
            "city": city_clean.title(),
            "temperature": 18.5,
            "feels_like": 17.2,
            "humidity": 65,
            "description": "Partly cloudy"
        }
        
        cache[city_clean.lower()] = {
            'data': demo_data,
            'time': datetime.now()
        }
        return demo_data
    
    # real API call
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            logger.info(f"Fetching weather for {city_clean}")
            resp = await client.get(BASE_URL, params={
                "q": city_clean,
                "appid": API_KEY,
                "units": "metric"
            })
            
        if resp.status_code == 404:
            logger.warning(f"City not found: {city_clean}")
            raise HTTPException(status_code=404, detail=f"City '{city_clean}' not found")
        elif resp.status_code == 401:
            logger.error("Invalid API key")
            raise HTTPException(status_code=500, detail="Weather service configuration error")
        elif resp.status_code != 200:
            logger.error(f"Weather API error: {resp.status_code}")
            raise HTTPException(status_code=503, detail="Weather service temporarily unavailable")
            
        weather = resp.json()
        
        # validate response structure
        if not all(key in weather for key in ["name", "main", "weather"]):
            logger.error(f"Invalid API response structure: {weather}")
            raise HTTPException(status_code=500, detail="Invalid weather data received")
        
        result = {
            "city": weather["name"],
            "temperature": round(weather["main"]["temp"], 1),
            "feels_like": round(weather["main"]["feels_like"], 1),
            "humidity": weather["main"]["humidity"],
            "description": weather["weather"][0]["description"].title()
        }
        
        # update cache
        cache[city_clean.lower()] = {
            'data': result,
            'time': datetime.now()
        }
        
        logger.info(f"Successfully fetched weather for {city_clean}")
        return result
        
    except httpx.TimeoutException:
        logger.error(f"Timeout fetching weather for {city_clean}")
        raise HTTPException(status_code=504, detail="Weather service timeout - try again later")
    except httpx.NetworkError:
        logger.error(f"Network error fetching weather for {city_clean}")
        raise HTTPException(status_code=503, detail="Network error - check your connection")
    except KeyError as e:
        logger.error(f"Missing data in API response: {e}")
        raise HTTPException(status_code=500, detail="Incomplete weather data received")
    except Exception as e:
        logger.error(f"Unexpected error for {city_clean}: {str(e)}")
        raise HTTPException(status_code=500, detail="Something went wrong - please try again")

@app.get("/health")
async def health():
    try:
        # quick health check - try to connect to weather API
        if API_KEY != "YOUR_OPENWEATHER_API_KEY":
            async with httpx.AsyncClient(timeout=5.0) as client:
                test_resp = await client.get(BASE_URL, params={
                    "q": "London",
                    "appid": API_KEY,
                    "units": "metric"
                })
                api_status = "ok" if test_resp.status_code in [200, 404] else "error"
        else:
            api_status = "demo_mode"
            
        return {
            "status": "healthy", 
            "cached_cities": len(cache),
            "api_status": api_status,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "degraded",
            "cached_cities": len(cache), 
            "api_status": "unreachable",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

if __name__ == "__main__":
    import uvicorn
    print("Starting weather app on http://localhost:8080")
    uvicorn.run(app, host="127.0.0.1", port=8080)