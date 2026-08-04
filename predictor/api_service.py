import requests
import logging
from django.core.cache import cache

logger = logging.getLogger(__name__)

class OpenMeteoService:
    """
    A dedicated service module for the Open-Meteo API suite.
    This separates API logic from Django views and allows for easy swapping
    of APIs in the future by maintaining a standardized return dictionary.
    """
    
    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
    
    TIMEOUT = 5 # seconds

    @staticmethod
    def get_live_city_data(city_name):
        """
        Fetches live AQI and weather data for a given city name.
        Uses caching to prevent unnecessary API calls.
        
        Args:
            city_name (str): Name of the city to search.
            
        Returns:
            dict: Standardized dictionary with data, or error message.
        """
        # Normalize city name for cache key
        cache_key = f"live_data_{city_name.lower().strip().replace(' ', '_')}"
        
        # 1. Check Cache (Requirement: Cache API responses for a short duration)
        cached_data = cache.get(cache_key)
        if cached_data:
            return cached_data

        try:
            # 2. Geocoding: Get coordinates for the city
            geo_response = requests.get(
                OpenMeteoService.GEOCODING_URL,
                params={"name": city_name, "count": 1, "language": "en", "format": "json"},
                timeout=OpenMeteoService.TIMEOUT
            )
            geo_response.raise_for_status()
            geo_data = geo_response.json()
            
            if "results" not in geo_data or len(geo_data["results"]) == 0:
                return {"error": f"City '{city_name}' not found. Please check the spelling."}
                
            city_info = geo_data["results"][0]
            lat = city_info["latitude"]
            lon = city_info["longitude"]
            resolved_name = f"{city_info.get('name')}, {city_info.get('country', '')}"
            
            # 3. Fetch Air Quality Data
            aqi_params = {
                "latitude": lat,
                "longitude": lon,
                "current": "european_aqi,pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone"
            }
            aqi_response = requests.get(OpenMeteoService.AQI_URL, params=aqi_params, timeout=OpenMeteoService.TIMEOUT)
            aqi_response.raise_for_status()
            aqi_data = aqi_response.json().get("current", {})
            
            # 4. Fetch Weather Data
            weather_params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
            }
            weather_response = requests.get(OpenMeteoService.WEATHER_URL, params=weather_params, timeout=OpenMeteoService.TIMEOUT)
            weather_response.raise_for_status()
            weather_data = weather_response.json().get("current", {})
            
            # 5. Standardize Output (Requirement: Modular architecture)
            result = {
                "success": True,
                "city_name": resolved_name.strip(", "),
                "aqi": aqi_data.get("european_aqi"),
                "pm25": aqi_data.get("pm2_5"),
                "pm10": aqi_data.get("pm10"),
                "co": aqi_data.get("carbon_monoxide"),
                "no2": aqi_data.get("nitrogen_dioxide"),
                "so2": aqi_data.get("sulphur_dioxide"),
                "o3": aqi_data.get("ozone"),
                "temperature": weather_data.get("temperature_2m"),
                "humidity": weather_data.get("relative_humidity_2m"),
                "wind_speed": weather_data.get("wind_speed_10m"),
                "last_updated": aqi_data.get("time", "").replace("T", " ")
            }
            
            # Cache the successful result for 15 minutes (900 seconds)
            cache.set(cache_key, result, timeout=900)
            return result
            
        except requests.exceptions.Timeout:
            logger.error("API Request Timed Out.")
            return {"error": "The weather service is currently too slow to respond. Please try again later."}
        except requests.exceptions.RequestException as e:
            logger.error(f"API Request Failed: {str(e)}")
            return {"error": "Unable to reach the live weather service at this time. Please check your connection."}
        except Exception as e:
            logger.error(f"Unexpected Error Parsing API Data: {str(e)}")
            return {"error": "An unexpected error occurred while processing the live data."}

    @staticmethod
    def get_dashboard_data(city_name):
        """
        Fetches comprehensive data for the dashboard, including hourly
        AQI forecast for the next 24 hours (used by Chart.js).
        """
        cache_key = f"dashboard_{city_name.lower().strip().replace(' ', '_')}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        # First get the basic live data
        base_data = OpenMeteoService.get_live_city_data(city_name)
        if "error" in base_data:
            return base_data

        try:
            # Geocode again (or extract from cache – the base call cached it)
            geo_response = requests.get(
                OpenMeteoService.GEOCODING_URL,
                params={"name": city_name, "count": 1, "language": "en", "format": "json"},
                timeout=OpenMeteoService.TIMEOUT
            )
            geo_data = geo_response.json()
            city_info = geo_data["results"][0]
            lat, lon = city_info["latitude"], city_info["longitude"]

            # Fetch hourly AQI forecast (next 24 hours)
            hourly_params = {
                "latitude": lat,
                "longitude": lon,
                "hourly": "european_aqi,pm2_5,pm10",
                "forecast_days": 2
            }
            hourly_resp = requests.get(OpenMeteoService.AQI_URL, params=hourly_params, timeout=OpenMeteoService.TIMEOUT)
            hourly_resp.raise_for_status()
            hourly_data = hourly_resp.json().get("hourly", {})

            # Take only the next 24 data points
            times = hourly_data.get("time", [])[:24]
            aqi_hourly = hourly_data.get("european_aqi", [])[:24]
            pm25_hourly = hourly_data.get("pm2_5", [])[:24]
            pm10_hourly = hourly_data.get("pm10", [])[:24]

            # Format time labels as "HH:MM"
            labels = [t.split("T")[1] if "T" in t else t for t in times]

            base_data["chart_labels"] = labels
            base_data["chart_aqi"] = aqi_hourly
            base_data["chart_pm25"] = pm25_hourly
            base_data["chart_pm10"] = pm10_hourly

            cache.set(cache_key, base_data, timeout=900)
            return base_data

        except Exception as e:
            logger.error(f"Dashboard chart data fetch failed: {str(e)}")
            # Return base data without charts – partial success is fine
            return base_data


# Expose generic functions to the views
def get_live_aqi(city_name):
    return OpenMeteoService.get_live_city_data(city_name)

def get_dashboard_aqi(city_name):
    return OpenMeteoService.get_dashboard_data(city_name)

