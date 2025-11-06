using UnityEngine;
using System.Collections;
using System.Collections.Generic;
using System;
using TMPro;
using UnityEngine.Networking;

[System.Serializable]
public class WeatherData
{
    public float temperature;
    public float humidity;
    public float windSpeed;
    public int windDirection;
    public float precipitation;
    public int cloudCover;
    public float visibility;
    public string weatherCode;
    public string weatherDescription;
    public float pressure;
    public DateTime timestamp;
    public float latitude;
    public float longitude;
}

[System.Serializable]
public class OpenMeteoResponse
{
    public float latitude;
    public float longitude;
    public string timezone;
    public CurrentWeather current_weather;
    public HourlyWeather hourly;
}

[System.Serializable]
public class CurrentWeather
{
    public float temperature;
    public float windspeed;
    public int winddirection;
    public int weathercode;
    public string time;
}

[System.Serializable]
public class HourlyWeather
{
    public string[] time;
    public float[] temperature_2m;
    public float[] relativehumidity_2m;
    public float[] precipitation;
    public int[] cloudcover;
    public float[] visibility;
    public float[] surface_pressure;
}

public class WeatherAPIManager : MonoBehaviour
{
    [Header("API Configuration")]
    public string primaryAPI = "open-meteo"; // "open-meteo", "weatherapi", "openweather"
    public string weatherAPIKey = ""; // For APIs that require keys
    public float cacheExpiryMinutes = 30f;
    
    [Header("Debug")]
    public bool enableDebugLogs = true;
    public TextMeshProUGUI debugDisplay;
    
    private Dictionary<string, WeatherData> weatherCache = new Dictionary<string, WeatherData>();
    private Dictionary<string, DateTime> cacheTimestamps = new Dictionary<string, DateTime>();
    
    // Weather code mappings for Open-Meteo
    private Dictionary<int, string> weatherCodeDescriptions = new Dictionary<int, string>
    {
        {0, "Clear sky"},
        {1, "Mainly clear"},
        {2, "Partly cloudy"},
        {3, "Overcast"},
        {45, "Fog"},
        {48, "Depositing rime fog"},
        {51, "Light drizzle"},
        {53, "Moderate drizzle"},
        {55, "Dense drizzle"},
        {61, "Slight rain"},
        {63, "Moderate rain"},
        {65, "Heavy rain"},
        {71, "Slight snow"},
        {73, "Moderate snow"},
        {75, "Heavy snow"},
        {77, "Snow grains"},
        {80, "Slight rain showers"},
        {81, "Moderate rain showers"},
        {82, "Violent rain showers"},
        {85, "Slight snow showers"},
        {86, "Heavy snow showers"},
        {95, "Thunderstorm"},
        {96, "Thunderstorm with slight hail"},
        {99, "Thunderstorm with heavy hail"}
    };
    
    public void GetCurrentWeather(float latitude, float longitude, System.Action<WeatherData> onSuccess, System.Action<string> onError)
    {
        string cacheKey = $"{latitude:F2},{longitude:F2}";
        
        // Check cache first
        if (IsWeatherCached(cacheKey))
        {
            if (enableDebugLogs) Debug.Log($"Weather data retrieved from cache for {cacheKey}");
            onSuccess?.Invoke(weatherCache[cacheKey]);
            return;
        }
        
        // Fetch new data
        StartCoroutine(FetchWeatherData(latitude, longitude, cacheKey, onSuccess, onError));
    }
    
    private bool IsWeatherCached(string cacheKey)
    {
        if (!weatherCache.ContainsKey(cacheKey) || !cacheTimestamps.ContainsKey(cacheKey))
            return false;
        
        DateTime cacheTime = cacheTimestamps[cacheKey];
        return (DateTime.Now - cacheTime).TotalMinutes < cacheExpiryMinutes;
    }
    
    private IEnumerator FetchWeatherData(float latitude, float longitude, string cacheKey, System.Action<WeatherData> onSuccess, System.Action<string> onError)
    {
        string url = "";
        
        switch (primaryAPI.ToLower())
        {
            case "open-meteo":
                url = BuildOpenMeteoURL(latitude, longitude);
                break;
            case "weatherapi":
                url = BuildWeatherAPIURL(latitude, longitude);
                break;
            case "openweather":
                url = BuildOpenWeatherURL(latitude, longitude);
                break;
            default:
                onError?.Invoke("Invalid API configuration");
                yield break;
        }
        
        if (enableDebugLogs) Debug.Log($"Fetching weather data from: {url}");
        
        using (UnityWebRequest request = UnityWebRequest.Get(url))
        {
            yield return request.SendWebRequest();
            
            if (request.result == UnityWebRequest.Result.Success)
            {
                try
                {
                    WeatherData weatherData = ParseWeatherResponse(request.downloadHandler.text, latitude, longitude);
                    
                    // Cache the data
                    weatherCache[cacheKey] = weatherData;
                    cacheTimestamps[cacheKey] = DateTime.Now;
                    
                    if (enableDebugLogs) Debug.Log($"Weather data fetched successfully for {cacheKey}");
                    onSuccess?.Invoke(weatherData);
                }
                catch (Exception e)
                {
                    string errorMsg = $"Error parsing weather data: {e.Message}";
                    if (enableDebugLogs) Debug.LogError(errorMsg);
                    onError?.Invoke(errorMsg);
                }
            }
            else
            {
                string errorMsg = $"Weather API request failed: {request.error}";
                if (enableDebugLogs) Debug.LogError(errorMsg);
                onError?.Invoke(errorMsg);
            }
        }
    }
    
    private string BuildOpenMeteoURL(float latitude, float longitude)
    {
        return $"https://api.open-meteo.com/v1/forecast?" +
               $"latitude={latitude}&longitude={longitude}" +
               $"&current_weather=true" +
               $"&hourly=temperature_2m,relativehumidity_2m,precipitation,cloudcover,visibility,surface_pressure" +
               $"&timezone=auto";
    }
    
    private string BuildWeatherAPIURL(float latitude, float longitude)
    {
        if (string.IsNullOrEmpty(weatherAPIKey))
        {
            Debug.LogError("WeatherAPI key is required but not set");
            return "";
        }
        
        return $"https://api.weatherapi.com/v1/current.json?" +
               $"key={weatherAPIKey}" +
               $"&q={latitude},{longitude}" +
               $"&aqi=no";
    }
    
    private string BuildOpenWeatherURL(float latitude, float longitude)
    {
        if (string.IsNullOrEmpty(weatherAPIKey))
        {
            Debug.LogError("OpenWeather API key is required but not set");
            return "";
        }
        
        return $"https://api.openweathermap.org/data/2.5/weather?" +
               $"lat={latitude}&lon={longitude}" +
               $"&appid={weatherAPIKey}" +
               $"&units=metric";
    }
    
    private WeatherData ParseWeatherResponse(string jsonResponse, float latitude, float longitude)
    {
        WeatherData weatherData = new WeatherData
        {
            latitude = latitude,
            longitude = longitude,
            timestamp = DateTime.Now
        };
        
        switch (primaryAPI.ToLower())
        {
            case "open-meteo":
                return ParseOpenMeteoResponse(jsonResponse, weatherData);
            case "weatherapi":
                return ParseWeatherAPIResponse(jsonResponse, weatherData);
            case "openweather":
                return ParseOpenWeatherResponse(jsonResponse, weatherData);
            default:
                throw new Exception("Unknown API type");
        }
    }
    
    private WeatherData ParseOpenMeteoResponse(string jsonResponse, WeatherData weatherData)
    {
        OpenMeteoResponse response = JsonUtility.FromJson<OpenMeteoResponse>(jsonResponse);
        
        weatherData.temperature = response.current_weather.temperature;
        weatherData.windSpeed = response.current_weather.windspeed;
        weatherData.windDirection = response.current_weather.winddirection;
        weatherData.weatherCode = response.current_weather.weathercode.ToString();
        weatherData.weatherDescription = GetWeatherDescription(response.current_weather.weathercode);
        
        // Get additional data from hourly if available
        if (response.hourly != null && response.hourly.time.Length > 0)
        {
            // Use current hour data (index 0)
            weatherData.humidity = response.hourly.relativehumidity_2m[0];
            weatherData.precipitation = response.hourly.precipitation[0];
            weatherData.cloudCover = response.hourly.cloudcover[0];
            weatherData.visibility = response.hourly.visibility[0];
            weatherData.pressure = response.hourly.surface_pressure[0];
        }
        
        return weatherData;
    }
    
    private WeatherData ParseWeatherAPIResponse(string jsonResponse, WeatherData weatherData)
    {
        // Parse WeatherAPI.com response format
        var response = JsonUtility.FromJson<WeatherAPIResponse>(jsonResponse);
        
        weatherData.temperature = response.current.temp_c;
        weatherData.humidity = response.current.humidity;
        weatherData.windSpeed = response.current.wind_kph / 3.6f; // Convert to m/s
        weatherData.windDirection = response.current.wind_degree;
        weatherData.precipitation = response.current.precip_mm;
        weatherData.cloudCover = response.current.cloud;
        weatherData.visibility = response.current.vis_km;
        weatherData.pressure = response.current.pressure_mb;
        weatherData.weatherDescription = response.current.condition.text;
        
        return weatherData;
    }
    
    private WeatherData ParseOpenWeatherResponse(string jsonResponse, WeatherData weatherData)
    {
        // Parse OpenWeatherMap response format
        var response = JsonUtility.FromJson<OpenWeatherResponse>(jsonResponse);
        
        weatherData.temperature = response.main.temp;
        weatherData.humidity = response.main.humidity;
        weatherData.windSpeed = response.wind.speed;
        weatherData.windDirection = response.wind.deg;
        weatherData.pressure = response.main.pressure;
        weatherData.cloudCover = response.clouds.all;
        weatherData.visibility = response.visibility / 1000f; // Convert to km
        weatherData.weatherDescription = response.weather[0].description;
        
        return weatherData;
    }
    
    private string GetWeatherDescription(int weatherCode)
    {
        return weatherCodeDescriptions.ContainsKey(weatherCode) 
            ? weatherCodeDescriptions[weatherCode] 
            : "Unknown weather condition";
    }
    
    public WeatherDescriptors GetWeatherDescriptors(WeatherData weather)
    {
        WeatherDescriptors descriptors = new WeatherDescriptors();
        
        // Temperature descriptors
        if (weather.temperature < 0)
            descriptors.temperatureCategory = "Very Cold";
        else if (weather.temperature < 10)
            descriptors.temperatureCategory = "Cold";
        else if (weather.temperature < 20)
            descriptors.temperatureCategory = "Cool";
        else if (weather.temperature < 30)
            descriptors.temperatureCategory = "Warm";
        else
            descriptors.temperatureCategory = "Hot";
        
        // Wind descriptors
        if (weather.windSpeed < 2)
            descriptors.windCategory = "Calm";
        else if (weather.windSpeed < 6)
            descriptors.windCategory = "Light breeze";
        else if (weather.windSpeed < 12)
            descriptors.windCategory = "Moderate breeze";
        else if (weather.windSpeed < 20)
            descriptors.windCategory = "Strong breeze";
        else
            descriptors.windCategory = "Strong wind";
        
        // Precipitation descriptors
        if (weather.precipitation < 0.1f)
            descriptors.precipitationCategory = "No precipitation";
        else if (weather.precipitation < 2.5f)
            descriptors.precipitationCategory = "Light precipitation";
        else if (weather.precipitation < 10f)
            descriptors.precipitationCategory = "Moderate precipitation";
        else
            descriptors.precipitationCategory = "Heavy precipitation";
        
        // Cloud cover descriptors
        if (weather.cloudCover < 25)
            descriptors.cloudCategory = "Clear";
        else if (weather.cloudCover < 50)
            descriptors.cloudCategory = "Partly cloudy";
        else if (weather.cloudCover < 75)
            descriptors.cloudCategory = "Mostly cloudy";
        else
            descriptors.cloudCategory = "Overcast";
        
        // Visibility descriptors
        if (weather.visibility > 10)
            descriptors.visibilityCategory = "Excellent visibility";
        else if (weather.visibility > 5)
            descriptors.visibilityCategory = "Good visibility";
        else if (weather.visibility > 1)
            descriptors.visibilityCategory = "Moderate visibility";
        else
            descriptors.visibilityCategory = "Poor visibility";
        
        // Humidity descriptors
        if (weather.humidity < 30)
            descriptors.humidityCategory = "Dry";
        else if (weather.humidity < 60)
            descriptors.humidityCategory = "Comfortable";
        else if (weather.humidity < 80)
            descriptors.humidityCategory = "Humid";
        else
            descriptors.humidityCategory = "Very humid";
        
        return descriptors;
    }
    
    public void DisplayWeatherInfo(WeatherData weather)
    {
        if (debugDisplay != null)
        {
            WeatherDescriptors descriptors = GetWeatherDescriptors(weather);
            
            string displayText = $"Weather at {weather.latitude:F2}, {weather.longitude:F2}\n" +
                               $"Temperature: {weather.temperature:F1}°C ({descriptors.temperatureCategory})\n" +
                               $"Humidity: {weather.humidity:F0}% ({descriptors.humidityCategory})\n" +
                               $"Wind: {weather.windSpeed:F1} m/s {GetWindDirection(weather.windDirection)} ({descriptors.windCategory})\n" +
                               $"Clouds: {weather.cloudCover}% ({descriptors.cloudCategory})\n" +
                               $"Visibility: {weather.visibility:F1} km ({descriptors.visibilityCategory})\n" +
                               $"Precipitation: {weather.precipitation:F1} mm ({descriptors.precipitationCategory})\n" +
                               $"Condition: {weather.weatherDescription}\n" +
                               $"Updated: {weather.timestamp:HH:mm}";
            
            debugDisplay.text = displayText;
        }
    }
    
    private string GetWindDirection(int degrees)
    {
        string[] directions = {"N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"};
        int index = Mathf.RoundToInt(degrees / 22.5f) % 16;
        return directions[index];
    }
    
    public void ClearCache()
    {
        weatherCache.Clear();
        cacheTimestamps.Clear();
        if (enableDebugLogs) Debug.Log("Weather cache cleared");
    }
}

[System.Serializable]
public class WeatherDescriptors
{
    public string temperatureCategory;
    public string windCategory;
    public string precipitationCategory;
    public string cloudCategory;
    public string visibilityCategory;
    public string humidityCategory;
}

// Supporting classes for different API responses
[System.Serializable]
public class WeatherAPIResponse
{
    public WeatherAPICurrent current;
}

[System.Serializable]
public class WeatherAPICurrent
{
    public float temp_c;
    public float humidity;
    public float wind_kph;
    public int wind_degree;
    public float precip_mm;
    public int cloud;
    public float vis_km;
    public float pressure_mb;
    public WeatherAPICondition condition;
}

[System.Serializable]
public class WeatherAPICondition
{
    public string text;
}

[System.Serializable]
public class OpenWeatherResponse
{
    public OpenWeatherMain main;
    public OpenWeatherWind wind;
    public OpenWeatherClouds clouds;
    public OpenWeatherWeather[] weather;
    public float visibility;
}

[System.Serializable]
public class OpenWeatherMain
{
    public float temp;
    public float humidity;
    public float pressure;
}

[System.Serializable]
public class OpenWeatherWind
{
    public float speed;
    public int deg;
}

[System.Serializable]
public class OpenWeatherClouds
{
    public int all;
}

[System.Serializable]
public class OpenWeatherWeather
{
    public string description;
}

