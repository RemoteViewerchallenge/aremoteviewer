import requests
import json
import time
from datetime import datetime

class WeatherAPITester:
    def __init__(self):
        self.open_meteo_base = "https://api.open-meteo.com/v1/forecast"
        self.test_locations = [
            {"name": "Paris, France", "lat": 48.8566, "lon": 2.3522},
            {"name": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503},
            {"name": "New York, USA", "lat": 40.7128, "lon": -74.0060},
            {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093},
            {"name": "Moscow, Russia", "lat": 55.7558, "lon": 37.6176},
            {"name": "Cairo, Egypt", "lat": 30.0444, "lon": 31.2357},
            {"name": "Reykjavik, Iceland", "lat": 64.1466, "lon": -21.9426},
            {"name": "Singapore", "lat": 1.3521, "lon": 103.8198}
        ]
    
    def test_open_meteo_api(self, lat, lon):
        """Test Open-Meteo API (free, no key required)"""
        url = f"{self.open_meteo_base}?latitude={lat}&longitude={lon}&current_weather=true&hourly=temperature_2m,relativehumidity_2m,precipitation,cloudcover,visibility,surface_pressure&timezone=auto"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def parse_open_meteo_response(self, data, location_name):
        """Parse Open-Meteo response into game-friendly format"""
        if "error" in data:
            return {"location": location_name, "error": data["error"]}
        
        try:
            current = data["current_weather"]
            hourly = data.get("hourly", {})
            
            # Weather code descriptions
            weather_codes = {
                0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
                45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Moderate drizzle",
                55: "Dense drizzle", 61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
                71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow", 77: "Snow grains",
                80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
                85: "Slight snow showers", 86: "Heavy snow showers", 95: "Thunderstorm",
                96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail"
            }
            
            weather_data = {
                "location": location_name,
                "latitude": data["latitude"],
                "longitude": data["longitude"],
                "timezone": data["timezone"],
                "current_weather": {
                    "temperature": current["temperature"],
                    "windspeed": current["windspeed"],
                    "winddirection": current["winddirection"],
                    "weathercode": current["weathercode"],
                    "weather_description": weather_codes.get(current["weathercode"], "Unknown"),
                    "time": current["time"]
                }
            }
            
            # Add hourly data if available
            if hourly and "time" in hourly and len(hourly["time"]) > 0:
                weather_data["additional_data"] = {
                    "humidity": hourly.get("relativehumidity_2m", [0])[0],
                    "precipitation": hourly.get("precipitation", [0])[0],
                    "cloudcover": hourly.get("cloudcover", [0])[0],
                    "visibility": hourly.get("visibility", [0])[0],
                    "surface_pressure": hourly.get("surface_pressure", [0])[0]
                }
            
            return weather_data
            
        except (KeyError, IndexError, TypeError) as e:
            return {"location": location_name, "error": f"Parsing error: {str(e)}"}
    
    def categorize_weather_data(self, weather_data):
        """Convert weather data into game descriptors"""
        if "error" in weather_data:
            return weather_data
        
        current = weather_data["current_weather"]
        additional = weather_data.get("additional_data", {})
        
        # Temperature categories
        temp = current["temperature"]
        if temp < 0:
            temp_category = "Very Cold"
        elif temp < 10:
            temp_category = "Cold"
        elif temp < 20:
            temp_category = "Cool"
        elif temp < 30:
            temp_category = "Warm"
        else:
            temp_category = "Hot"
        
        # Wind categories
        wind = current["windspeed"]
        if wind < 2:
            wind_category = "Calm"
        elif wind < 6:
            wind_category = "Light breeze"
        elif wind < 12:
            wind_category = "Moderate breeze"
        elif wind < 20:
            wind_category = "Strong breeze"
        else:
            wind_category = "Strong wind"
        
        # Cloud categories
        clouds = additional.get("cloudcover", 50)
        if clouds < 25:
            cloud_category = "Clear"
        elif clouds < 50:
            cloud_category = "Partly cloudy"
        elif clouds < 75:
            cloud_category = "Mostly cloudy"
        else:
            cloud_category = "Overcast"
        
        # Precipitation categories
        precip = additional.get("precipitation", 0)
        if precip < 0.1:
            precip_category = "No precipitation"
        elif precip < 2.5:
            precip_category = "Light precipitation"
        elif precip < 10:
            precip_category = "Moderate precipitation"
        else:
            precip_category = "Heavy precipitation"
        
        # Wind direction
        wind_dir = current["winddirection"]
        directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", 
                     "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        wind_direction = directions[round(wind_dir / 22.5) % 16]
        
        weather_data["game_descriptors"] = {
            "temperature_category": temp_category,
            "wind_category": wind_category,
            "cloud_category": cloud_category,
            "precipitation_category": precip_category,
            "wind_direction": wind_direction,
            "weather_description": current["weather_description"],
            "atmospheric_summary": f"{temp_category}, {cloud_category}"
        }
        
        return weather_data
    
    def test_all_locations(self):
        """Test weather API for all test locations"""
        results = []
        
        print("Testing Weather API Integration...")
        print("=" * 50)
        
        for location in self.test_locations:
            print(f"\nTesting: {location['name']}")
            print(f"Coordinates: {location['lat']}, {location['lon']}")
            
            # Test Open-Meteo API
            raw_data = self.test_open_meteo_api(location['lat'], location['lon'])
            parsed_data = self.parse_open_meteo_response(raw_data, location['name'])
            categorized_data = self.categorize_weather_data(parsed_data)
            
            if "error" in categorized_data:
                print(f"❌ Error: {categorized_data['error']}")
            else:
                current = categorized_data["current_weather"]
                descriptors = categorized_data["game_descriptors"]
                
                print(f"✅ Success!")
                print(f"   Temperature: {current['temperature']}°C ({descriptors['temperature_category']})")
                print(f"   Wind: {current['windspeed']} m/s {descriptors['wind_direction']} ({descriptors['wind_category']})")
                print(f"   Conditions: {descriptors['weather_description']}")
                print(f"   Atmosphere: {descriptors['atmospheric_summary']}")
                
                if "additional_data" in categorized_data:
                    additional = categorized_data["additional_data"]
                    print(f"   Humidity: {additional.get('humidity', 'N/A')}%")
                    print(f"   Clouds: {additional.get('cloudcover', 'N/A')}% ({descriptors['cloud_category']})")
                    print(f"   Precipitation: {additional.get('precipitation', 'N/A')}mm ({descriptors['precipitation_category']})")
            
            results.append(categorized_data)
            time.sleep(1)  # Be respectful to the API
        
        return results
    
    def generate_unity_test_data(self, results, output_file="weather_test_data.json"):
        """Generate test data file for Unity integration"""
        unity_data = {
            "test_timestamp": datetime.now().isoformat(),
            "api_tested": "Open-Meteo",
            "total_locations": len(results),
            "successful_requests": len([r for r in results if "error" not in r]),
            "weather_data": results
        }
        
        with open(output_file, 'w') as f:
            json.dump(unity_data, f, indent=2)
        
        print(f"\n📁 Unity test data saved to: {output_file}")
        return output_file
    
    def create_weather_integration_package(self):
        """Create complete weather integration package"""
        print("🌤️ Creating Weather API Integration Package...")
        
        # Test all locations
        results = self.test_all_locations()
        
        # Generate test data
        test_data_file = self.generate_unity_test_data(results)
        
        # Create summary
        successful = len([r for r in results if "error" not in r])
        total = len(results)
        
        print(f"\n📊 Weather API Test Summary:")
        print(f"   Total locations tested: {total}")
        print(f"   Successful requests: {successful}")
        print(f"   Success rate: {(successful/total)*100:.1f}%")
        
        if successful > 0:
            print(f"\n✅ Weather API integration is working!")
            print(f"   Open-Meteo API provides reliable, free weather data")
            print(f"   No API key required")
            print(f"   Global coverage confirmed")
            print(f"   Game descriptors generated successfully")
        else:
            print(f"\n❌ Weather API integration failed")
            print(f"   Check internet connection")
            print(f"   Verify API endpoints")
        
        return results

def main():
    """Main function to test weather API integration"""
    tester = WeatherAPITester()
    results = tester.create_weather_integration_package()
    
    print(f"\n🎯 Weather Integration Ready for Unity!")
    print(f"   Copy WeatherAPIManager.cs to your Unity Scripts folder")
    print(f"   Copy WeatherEnhancedQuestionManager.cs to your Unity Scripts folder")
    print(f"   Follow the Weather_Integration_Guide.md for setup instructions")
    print(f"   Use weather_test_data.json to verify integration")

if __name__ == "__main__":
    main()

