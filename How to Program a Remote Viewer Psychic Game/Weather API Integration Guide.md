# Weather API Integration Guide

## Overview
The Weather API Integration system adds real-time atmospheric conditions to your remote viewing game, providing accurate and timely weather descriptors that enhance the authenticity and challenge of remote viewing sessions.

## Key Features

### 🌤️ **Multi-API Support**
- **Open-Meteo** (Primary) - Free, no API key required
- **WeatherAPI.com** - Freemium with API key
- **OpenWeatherMap** - Popular with API key
- **Automatic Fallback** - Simulated weather if APIs fail

### 🎯 **Weather-Enhanced Questions**
- **Real-time Integration** - Questions adapt to current weather conditions
- **Weather-Specific Questions** - Direct atmospheric condition queries
- **Enhanced Accuracy Scoring** - Bonus points for weather accuracy
- **Intelligent Fallbacks** - Simulated weather based on location and season

### 📊 **Advanced Scoring**
- **Weather Accuracy Bonus** - Extra points for correct weather impressions
- **Real-Time Data Bonus** - Bonus for using live weather data
- **Category-Specific Scoring** - Temperature, wind, precipitation accuracy
- **Psychic Potential Enhancement** - Weather accuracy contributes to overall psychic assessment

## Files Included

### Unity Scripts:
1. **WeatherAPIManager.cs** - Core weather API integration
2. **WeatherEnhancedQuestionManager.cs** - Weather-enhanced question system

### Features:
- Multi-API support with automatic failover
- Weather data caching (30-minute default)
- Real-time weather descriptors
- Enhanced question generation
- Weather-specific scoring bonuses

## API Configuration

### Open-Meteo (Recommended - Free)
```csharp
// No API key required
primaryAPI = "open-meteo";
weatherAPIKey = ""; // Leave empty
```

**Advantages:**
- Completely free
- No API key required
- High-quality data
- Good global coverage
- No rate limits for reasonable use

### WeatherAPI.com (Freemium)
```csharp
primaryAPI = "weatherapi";
weatherAPIKey = "your_api_key_here";
```

**Free Tier:**
- 1 million calls/month
- Current weather data
- API key required

### OpenWeatherMap (Popular)
```csharp
primaryAPI = "openweather";
weatherAPIKey = "your_api_key_here";
```

**Free Tier:**
- 1,000 calls/day
- Current weather data
- API key required

## Unity Integration Steps

### 1. Scene Setup
Add these GameObjects to your scene:
```
WeatherManager (Empty GameObject)
├── WeatherAPIManager (Script)
└── WeatherEnhancedQuestionManager (Script)
```

### 2. Component Configuration

#### WeatherAPIManager Settings:
- **Primary API**: Choose your preferred weather service
- **Weather API Key**: Enter API key if required
- **Cache Expiry Minutes**: How long to cache weather data (default: 30)
- **Enable Debug Logs**: For development debugging
- **Debug Display**: Optional UI text for weather info display

#### WeatherEnhancedQuestionManager Settings:
- **Weather Manager**: Reference to WeatherAPIManager
- **Use Real Time Weather**: Enable/disable live weather integration
- **Weather Timeout Seconds**: Max time to wait for weather data
- **Questions Per Session**: Number of questions including weather-enhanced ones

### 3. UI Setup
Create UI elements for the enhanced question system:

#### Required UI Elements:
- **Question Panel**: Container for question UI
- **Question Text**: Display for question text
- **Answer Buttons**: Array of buttons for multiple choice answers
- **Weather Info Text**: Display current weather conditions
- **Weather Loading Indicator**: Show while fetching weather data

#### Example UI Hierarchy:
```
Canvas
├── QuestionPanel
│   ├── QuestionText (TextMeshPro)
│   ├── AnswerButtonsContainer
│   │   ├── AnswerButton1 (Button + TextMeshPro)
│   │   ├── AnswerButton2 (Button + TextMeshPro)
│   │   ├── AnswerButton3 (Button + TextMeshPro)
│   │   └── AnswerButton4 (Button + TextMeshPro)
│   ├── WeatherInfoText (TextMeshPro)
│   └── WeatherLoadingIndicator (GameObject)
```

## Weather Data Integration

### Weather Descriptors
The system automatically categorizes weather data into psychic-friendly descriptors:

#### Temperature Categories:
- Very Cold (< 0°C)
- Cold (0-10°C)
- Cool (10-20°C)
- Warm (20-30°C)
- Hot (> 30°C)

#### Wind Categories:
- Calm (< 2 m/s)
- Light breeze (2-6 m/s)
- Moderate breeze (6-12 m/s)
- Strong breeze (12-20 m/s)
- Strong wind (> 20 m/s)

#### Cloud Categories:
- Clear (< 25% cloud cover)
- Partly cloudy (25-50%)
- Mostly cloudy (50-75%)
- Overcast (> 75%)

#### Precipitation Categories:
- No precipitation (< 0.1mm)
- Light precipitation (0.1-2.5mm)
- Moderate precipitation (2.5-10mm)
- Heavy precipitation (> 10mm)

### Enhanced Question Types

#### Weather-Enhanced Questions:
1. **Temperature Questions** - Adapted to current temperature
2. **Feelings Questions** - Emotional atmosphere influenced by weather
3. **Sounds Questions** - Wind/rain sounds based on conditions
4. **Movement Questions** - Activity levels affected by weather

#### Weather-Specific Questions:
1. **Atmospheric Conditions** - Direct weather condition queries
2. **Wind Conditions** - Wind speed and direction (if significant)
3. **Precipitation Status** - Rain/snow conditions
4. **Visibility Conditions** - Clear/foggy conditions

## Code Integration

### Starting a Weather-Enhanced Session:
```csharp
public class YourGameManager : MonoBehaviour
{
    public WeatherEnhancedQuestionManager weatherQuestionManager;
    
    public void StartRemoteViewingSession(Target target)
    {
        // Start weather-enhanced session
        weatherQuestionManager.StartWeatherEnhancedSession(target);
    }
}
```

### Handling Results:
```csharp
public void OnSessionComplete(WeatherEnhancedResults results)
{
    Debug.Log($"Overall Accuracy: {results.overallAccuracy}%");
    Debug.Log($"Weather Accuracy: {results.weatherAccuracy}%");
    Debug.Log($"Psychic Potential: {results.psychicPotentialScore}%");
    
    if (results.weatherBonus > 0)
        Debug.Log($"Weather Bonus: +{results.weatherBonus}%");
}
```

## Performance Considerations

### Caching Strategy:
- Weather data cached for 30 minutes by default
- Reduces API calls and improves performance
- Cache key based on coordinates (rounded to 2 decimal places)

### Timeout Handling:
- 10-second timeout for weather API calls
- Automatic fallback to simulated weather
- No interruption to game flow

### API Rate Limits:
- Open-Meteo: No strict limits for reasonable use
- WeatherAPI: 1 million calls/month (free tier)
- OpenWeatherMap: 1,000 calls/day (free tier)

## Error Handling

### Automatic Fallbacks:
1. **API Failure** → Simulated weather based on location/season
2. **Network Timeout** → Simulated weather
3. **Invalid Response** → Simulated weather
4. **Missing API Key** → Open-Meteo (no key required)

### Simulated Weather Generation:
- Realistic temperatures based on latitude and season
- Plausible humidity, wind, and precipitation values
- Maintains game flow even without internet connection

## Testing and Validation

### Test Scenarios:
1. **Normal Operation** - Verify weather data fetching and question enhancement
2. **API Failure** - Test fallback to simulated weather
3. **Network Timeout** - Verify timeout handling
4. **Invalid Coordinates** - Test error handling
5. **Cache Functionality** - Verify data caching and expiry

### Debug Features:
- Enable debug logs for detailed API interaction logging
- Weather info display for verification
- Cache status monitoring

## Future Enhancements

### Planned Features:
- **Historical Weather** - Past weather data for historical targets
- **Weather Forecasting** - Future weather predictions for planning
- **Seasonal Adjustments** - Enhanced seasonal weather patterns
- **Climate Zone Integration** - Biome-specific weather patterns
- **Weather Alerts** - Severe weather condition notifications

### Advanced Integration:
- **Satellite Data** - Real-time satellite imagery integration
- **Microclimate Detection** - Local weather variations
- **Weather Pattern Analysis** - Long-term weather trend analysis

## Troubleshooting

### Common Issues:

#### Weather Data Not Loading:
1. Check internet connection
2. Verify API key (if required)
3. Check API service status
4. Review Unity console for error messages

#### Incorrect Weather Data:
1. Verify coordinate accuracy
2. Check timezone settings
3. Confirm API response format
4. Review weather data parsing

#### Performance Issues:
1. Adjust cache expiry time
2. Reduce timeout duration
3. Optimize API call frequency
4. Consider using simulated weather for testing

This weather integration system provides a sophisticated layer of realism to your remote viewing game, making the experience more authentic and challenging while maintaining scientific rigor in the assessment of psychic abilities.

