using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine.UI;

public class WeatherEnhancedQuestionManager : MonoBehaviour
{
    [Header("Weather Integration")]
    public WeatherAPIManager weatherManager;
    public bool useRealTimeWeather = true;
    public float weatherTimeoutSeconds = 10f;
    
    [Header("UI References")]
    public GameObject questionPanel;
    public TextMeshProUGUI questionText;
    public Button[] answerButtons;
    public TextMeshProUGUI weatherInfoText;
    public GameObject weatherLoadingIndicator;
    
    [Header("Question Configuration")]
    public int questionsPerSession = 8;
    public float questionTimeLimit = 30f;
    
    private Target currentTarget;
    private WeatherData currentWeatherData;
    private List<EnhancedQuestion> currentQuestions;
    private int currentQuestionIndex = 0;
    private List<PlayerAnswer> playerAnswers;
    private bool weatherDataLoaded = false;
    private float questionStartTime;
    
    private EnhancedQuestionManager baseQuestionManager;
    
    private void Start()
    {
        baseQuestionManager = GetComponent<EnhancedQuestionManager>();
        if (weatherManager == null)
            weatherManager = FindObjectOfType<WeatherAPIManager>();
        
        playerAnswers = new List<PlayerAnswer>();
    }
    
    public void StartWeatherEnhancedSession(Target target)
    {
        currentTarget = target;
        currentQuestionIndex = 0;
        playerAnswers.Clear();
        weatherDataLoaded = false;
        
        questionPanel.SetActive(true);
        
        if (weatherLoadingIndicator != null)
            weatherLoadingIndicator.SetActive(true);
        
        // Show loading message
        questionText.text = "Gathering current atmospheric conditions for target location...";
        
        // Disable answer buttons during loading
        foreach (var button in answerButtons)
            button.interactable = false;
        
        if (useRealTimeWeather && weatherManager != null)
        {
            // Fetch real-time weather data
            weatherManager.GetCurrentWeather(
                target.latitude, 
                target.longitude,
                OnWeatherDataReceived,
                OnWeatherDataError
            );
            
            // Set timeout for weather data
            Invoke(nameof(OnWeatherTimeout), weatherTimeoutSeconds);
        }
        else
        {
            // Use simulated weather data
            GenerateSimulatedWeather();
            OnWeatherDataReceived(currentWeatherData);
        }
    }
    
    private void OnWeatherDataReceived(WeatherData weatherData)
    {
        CancelInvoke(nameof(OnWeatherTimeout));
        
        currentWeatherData = weatherData;
        weatherDataLoaded = true;
        
        if (weatherLoadingIndicator != null)
            weatherLoadingIndicator.SetActive(false);
        
        // Display weather info
        if (weatherInfoText != null)
        {
            WeatherDescriptors descriptors = weatherManager.GetWeatherDescriptors(weatherData);
            weatherInfoText.text = $"Current conditions: {descriptors.temperatureCategory}, {descriptors.cloudCategory}";
        }
        
        // Generate weather-enhanced questions
        GenerateWeatherEnhancedQuestions();
        
        // Start the first question
        DisplayCurrentQuestion();
    }
    
    private void OnWeatherDataError(string error)
    {
        CancelInvoke(nameof(OnWeatherTimeout));
        
        Debug.LogWarning($"Weather data fetch failed: {error}. Using simulated data.");
        
        // Fall back to simulated weather
        GenerateSimulatedWeather();
        OnWeatherDataReceived(currentWeatherData);
    }
    
    private void OnWeatherTimeout()
    {
        Debug.LogWarning("Weather data fetch timed out. Using simulated data.");
        
        // Fall back to simulated weather
        GenerateSimulatedWeather();
        OnWeatherDataReceived(currentWeatherData);
    }
    
    private void GenerateSimulatedWeather()
    {
        // Generate plausible weather data based on location and season
        currentWeatherData = new WeatherData
        {
            latitude = currentTarget.latitude,
            longitude = currentTarget.longitude,
            temperature = GenerateRealisticTemperature(),
            humidity = Random.Range(30f, 90f),
            windSpeed = Random.Range(0f, 15f),
            windDirection = Random.Range(0, 360),
            cloudCover = Random.Range(0, 100),
            precipitation = Random.Range(0f, 5f),
            visibility = Random.Range(5f, 20f),
            pressure = Random.Range(980f, 1030f),
            weatherDescription = "Simulated conditions",
            timestamp = System.DateTime.Now
        };
    }
    
    private float GenerateRealisticTemperature()
    {
        // Generate temperature based on latitude and season
        float baseTemp = 15f; // Base temperature
        
        // Latitude effect (colder towards poles)
        float latitudeEffect = -Mathf.Abs(currentTarget.latitude) * 0.5f;
        
        // Seasonal variation (simplified)
        int month = System.DateTime.Now.Month;
        float seasonalEffect = 0f;
        
        if (currentTarget.latitude > 0) // Northern hemisphere
        {
            seasonalEffect = Mathf.Sin((month - 3) * Mathf.PI / 6) * 15f;
        }
        else // Southern hemisphere
        {
            seasonalEffect = Mathf.Sin((month - 9) * Mathf.PI / 6) * 15f;
        }
        
        // Random variation
        float randomVariation = Random.Range(-5f, 5f);
        
        return baseTemp + latitudeEffect + seasonalEffect + randomVariation;
    }
    
    private void GenerateWeatherEnhancedQuestions()
    {
        currentQuestions = new List<EnhancedQuestion>();
        
        // Get base questions from the enhanced question manager
        var baseQuestions = baseQuestionManager.GenerateQuestionsForTarget(currentTarget);
        
        // Enhance questions with weather data
        foreach (var baseQuestion in baseQuestions.Take(questionsPerSession))
        {
            EnhancedQuestion enhancedQuestion = EnhanceQuestionWithWeather(baseQuestion);
            currentQuestions.Add(enhancedQuestion);
        }
        
        // Add weather-specific questions
        AddWeatherSpecificQuestions();
        
        // Shuffle questions
        currentQuestions = currentQuestions.OrderBy(q => Random.value).ToList();
    }
    
    private EnhancedQuestion EnhanceQuestionWithWeather(EnhancedQuestion baseQuestion)
    {
        WeatherDescriptors descriptors = weatherManager.GetWeatherDescriptors(currentWeatherData);
        
        // Modify questions based on current weather
        switch (baseQuestion.category)
        {
            case "temperature":
                return EnhanceTemperatureQuestion(baseQuestion, descriptors);
            case "feelings":
                return EnhanceFeelingsQuestion(baseQuestion, descriptors);
            case "sounds":
                return EnhanceSoundsQuestion(baseQuestion, descriptors);
            case "movement":
                return EnhanceMovementQuestion(baseQuestion, descriptors);
            default:
                return baseQuestion; // Return unchanged for other categories
        }
    }
    
    private EnhancedQuestion EnhanceTemperatureQuestion(EnhancedQuestion baseQuestion, WeatherDescriptors descriptors)
    {
        // Adjust temperature question based on actual weather
        var enhancedQuestion = baseQuestion;
        
        // Make the correct answer more likely to match actual conditions
        if (descriptors.temperatureCategory == "Very Cold" || descriptors.temperatureCategory == "Cold")
        {
            enhancedQuestion.correctAnswerIndex = 0; // Very Cold option
        }
        else if (descriptors.temperatureCategory == "Cool")
        {
            enhancedQuestion.correctAnswerIndex = 1; // Cool option
        }
        else if (descriptors.temperatureCategory == "Warm")
        {
            enhancedQuestion.correctAnswerIndex = 2; // Warm option
        }
        else if (descriptors.temperatureCategory == "Hot")
        {
            enhancedQuestion.correctAnswerIndex = 3; // Very Hot option
        }
        
        return enhancedQuestion;
    }
    
    private EnhancedQuestion EnhanceFeelingsQuestion(EnhancedQuestion baseQuestion, WeatherDescriptors descriptors)
    {
        // Adjust emotional atmosphere based on weather
        var enhancedQuestion = baseQuestion;
        
        // Weather can influence the emotional "feel" of a place
        if (currentWeatherData.precipitation > 2f || descriptors.cloudCategory == "Overcast")
        {
            // Rainy/overcast weather might feel more somber
            enhancedQuestion.answers[0] = "Melancholic";
            enhancedQuestion.answers[1] = "Peaceful";
            enhancedQuestion.answers[2] = "Mysterious";
            enhancedQuestion.answers[3] = "Contemplative";
        }
        else if (descriptors.cloudCategory == "Clear" && descriptors.temperatureCategory == "Warm")
        {
            // Clear, warm weather might feel more energetic
            enhancedQuestion.answers[0] = "Energetic";
            enhancedQuestion.answers[1] = "Joyful";
            enhancedQuestion.answers[2] = "Vibrant";
            enhancedQuestion.answers[3] = "Peaceful";
        }
        
        return enhancedQuestion;
    }
    
    private EnhancedQuestion EnhanceSoundsQuestion(EnhancedQuestion baseQuestion, WeatherDescriptors descriptors)
    {
        // Adjust sound expectations based on weather
        var enhancedQuestion = baseQuestion;
        
        if (currentWeatherData.windSpeed > 10f)
        {
            // Windy conditions
            enhancedQuestion.answers[0] = "Wind sounds";
            enhancedQuestion.answers[1] = "Natural sounds";
            enhancedQuestion.answers[2] = "Rustling";
            enhancedQuestion.answers[3] = "Quiet";
            enhancedQuestion.correctAnswerIndex = 0;
        }
        else if (currentWeatherData.precipitation > 1f)
        {
            // Rainy conditions
            enhancedQuestion.answers[0] = "Rain sounds";
            enhancedQuestion.answers[1] = "Water dripping";
            enhancedQuestion.answers[2] = "Natural sounds";
            enhancedQuestion.answers[3] = "Quiet";
            enhancedQuestion.correctAnswerIndex = 0;
        }
        
        return enhancedQuestion;
    }
    
    private EnhancedQuestion EnhanceMovementQuestion(EnhancedQuestion baseQuestion, WeatherDescriptors descriptors)
    {
        // Adjust movement expectations based on weather
        var enhancedQuestion = baseQuestion;
        
        if (currentWeatherData.windSpeed > 8f)
        {
            // Windy conditions suggest movement
            enhancedQuestion.correctAnswerIndex = 2; // Active movement
        }
        else if (currentWeatherData.precipitation > 2f)
        {
            // Heavy rain might reduce activity
            enhancedQuestion.correctAnswerIndex = 0; // Static
        }
        
        return enhancedQuestion;
    }
    
    private void AddWeatherSpecificQuestions()
    {
        WeatherDescriptors descriptors = weatherManager.GetWeatherDescriptors(currentWeatherData);
        
        // Add a weather-specific question
        EnhancedQuestion weatherQuestion = new EnhancedQuestion
        {
            category = "weather_conditions",
            questionText = "What are the current atmospheric conditions at this location?",
            answers = new string[]
            {
                descriptors.temperatureCategory + ", " + descriptors.cloudCategory,
                GetRandomWeatherCombination(),
                GetRandomWeatherCombination(),
                GetRandomWeatherCombination()
            },
            correctAnswerIndex = 0,
            difficulty = 0.8f,
            weight = 1.2f // Higher weight for weather questions
        };
        
        currentQuestions.Add(weatherQuestion);
        
        // Add wind condition question if significant wind
        if (currentWeatherData.windSpeed > 5f)
        {
            EnhancedQuestion windQuestion = new EnhancedQuestion
            {
                category = "wind_conditions",
                questionText = "What are the wind conditions at this location?",
                answers = new string[]
                {
                    descriptors.windCategory,
                    "Calm",
                    "Strong gale",
                    "Variable winds"
                },
                correctAnswerIndex = 0,
                difficulty = 0.7f,
                weight = 1.0f
            };
            
            currentQuestions.Add(windQuestion);
        }
    }
    
    private string GetRandomWeatherCombination()
    {
        string[] temperatures = {"Very Cold", "Cool", "Warm", "Hot"};
        string[] clouds = {"Clear", "Partly cloudy", "Mostly cloudy", "Overcast"};
        
        return temperatures[Random.Range(0, temperatures.Length)] + ", " + 
               clouds[Random.Range(0, clouds.Length)];
    }
    
    private void DisplayCurrentQuestion()
    {
        if (currentQuestionIndex >= currentQuestions.Count)
        {
            EndSession();
            return;
        }
        
        var question = currentQuestions[currentQuestionIndex];
        questionText.text = question.questionText;
        
        // Set up answer buttons
        for (int i = 0; i < answerButtons.Length && i < question.answers.Length; i++)
        {
            answerButtons[i].gameObject.SetActive(true);
            answerButtons[i].GetComponentInChildren<TextMeshProUGUI>().text = question.answers[i];
            answerButtons[i].interactable = true;
            
            int answerIndex = i; // Capture for closure
            answerButtons[i].onClick.RemoveAllListeners();
            answerButtons[i].onClick.AddListener(() => OnAnswerSelected(answerIndex));
        }
        
        // Hide unused buttons
        for (int i = question.answers.Length; i < answerButtons.Length; i++)
        {
            answerButtons[i].gameObject.SetActive(false);
        }
        
        questionStartTime = Time.time;
    }
    
    public void OnAnswerSelected(int answerIndex)
    {
        float responseTime = Time.time - questionStartTime;
        var question = currentQuestions[currentQuestionIndex];
        
        PlayerAnswer answer = new PlayerAnswer
        {
            questionIndex = currentQuestionIndex,
            selectedAnswer = answerIndex,
            correctAnswer = question.correctAnswerIndex,
            responseTime = responseTime,
            category = question.category,
            difficulty = question.difficulty,
            weight = question.weight,
            isCorrect = answerIndex == question.correctAnswerIndex
        };
        
        playerAnswers.Add(answer);
        
        // Disable buttons to prevent multiple selections
        foreach (var button in answerButtons)
            button.interactable = false;
        
        // Move to next question after a brief delay
        Invoke(nameof(NextQuestion), 1f);
    }
    
    private void NextQuestion()
    {
        currentQuestionIndex++;
        DisplayCurrentQuestion();
    }
    
    private void EndSession()
    {
        questionPanel.SetActive(false);
        
        // Calculate enhanced scores including weather accuracy
        WeatherEnhancedResults results = CalculateWeatherEnhancedResults();
        
        // Display results or pass to next system
        DisplayResults(results);
    }
    
    private WeatherEnhancedResults CalculateWeatherEnhancedResults()
    {
        var results = new WeatherEnhancedResults();
        
        // Calculate base scores using the enhanced question manager
        var baseResults = baseQuestionManager.CalculateEnhancedResults(playerAnswers);
        
        // Copy base results
        results.overallAccuracy = baseResults.overallAccuracy;
        results.psychicPotentialScore = baseResults.psychicPotentialScore;
        results.categoryScores = baseResults.categoryScores;
        results.consistencyBonus = baseResults.consistencyBonus;
        results.difficultyBonus = baseResults.difficultyBonus;
        
        // Calculate weather-specific accuracy
        var weatherQuestions = playerAnswers.Where(a => 
            currentQuestions[a.questionIndex].category.Contains("weather") ||
            currentQuestions[a.questionIndex].category.Contains("temperature") ||
            currentQuestions[a.questionIndex].category.Contains("wind")).ToList();
        
        if (weatherQuestions.Count > 0)
        {
            results.weatherAccuracy = weatherQuestions.Average(q => q.isCorrect ? 100f : 0f);
            
            // Weather accuracy bonus
            if (results.weatherAccuracy > 75f)
            {
                results.weatherBonus = 10f;
                results.psychicPotentialScore += results.weatherBonus;
            }
        }
        
        // Real-time data bonus
        if (weatherDataLoaded && useRealTimeWeather)
        {
            results.realTimeDataBonus = 5f;
            results.psychicPotentialScore += results.realTimeDataBonus;
        }
        
        return results;
    }
    
    private void DisplayResults(WeatherEnhancedResults results)
    {
        string resultsText = $"Session Complete!\n\n" +
                           $"Overall Accuracy: {results.overallAccuracy:F1}%\n" +
                           $"Weather Accuracy: {results.weatherAccuracy:F1}%\n" +
                           $"Psychic Potential: {results.psychicPotentialScore:F1}%\n";
        
        if (results.weatherBonus > 0)
            resultsText += $"Weather Bonus: +{results.weatherBonus:F1}%\n";
        
        if (results.realTimeDataBonus > 0)
            resultsText += $"Real-Time Data Bonus: +{results.realTimeDataBonus:F1}%\n";
        
        Debug.Log(resultsText);
        
        // You can display this in a UI panel or pass to other systems
    }
}

[System.Serializable]
public class WeatherEnhancedResults
{
    public float overallAccuracy;
    public float weatherAccuracy;
    public float psychicPotentialScore;
    public float weatherBonus;
    public float realTimeDataBonus;
    public float consistencyBonus;
    public float difficultyBonus;
    public Dictionary<string, float> categoryScores;
}

