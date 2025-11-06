using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine.UI;

[System.Serializable]
public class EnhancedQuestion
{
    public int id;
    public string category;
    public string questionText;
    public string[] options;
    public int correctAnswer;
    public float weight;
    public int difficultyLevel;
    public string explanation;
}

[System.Serializable]
public class QuestionResult
{
    public int questionId;
    public int playerAnswer;
    public int correctAnswer;
    public bool isCorrect;
    public string category;
    public float weight;
    public int difficultyLevel;
    public float responseTimeSeconds;
    public int confidenceLevel;
    public float partialCredit;
}

[System.Serializable]
public class SessionScore
{
    public float totalScore;
    public float weightedScore;
    public float accuracy;
    public float baseScore;
    public float consistencyBonus;
    public float difficultyBonus;
    public Dictionary<string, CategoryStats> categoryBreakdown;
    public PsychicIndicators psychicIndicators;
}

[System.Serializable]
public class CategoryStats
{
    public int total;
    public int correct;
    public float accuracy;
    public float weightedAccuracy;
}

[System.Serializable]
public class PsychicIndicators
{
    public float intuitiveResponseRatio;
    public float confidenceAccuracyCorrelation;
    public float subjectiveAccuracy;
    public float patternAvoidance;
}

public class EnhancedQuestionManager : MonoBehaviour
{
    [Header("UI References")]
    public GameObject questionPanel;
    public TextMeshProUGUI questionText;
    public Button[] optionButtons;
    public TextMeshProUGUI[] optionTexts;
    public Slider confidenceSlider;
    public TextMeshProUGUI confidenceLabel;
    public TextMeshProUGUI timerText;
    public TextMeshProUGUI progressText;
    
    [Header("Results UI")]
    public GameObject resultsPanel;
    public TextMeshProUGUI totalScoreText;
    public TextMeshProUGUI accuracyText;
    public TextMeshProUGUI psychicScoreText;
    public Transform categoryBreakdownParent;
    public GameObject categoryStatsPrefab;
    
    [Header("Session Settings")]
    public float maxQuestionTime = 30f;
    public bool requireConfidenceRating = true;
    
    private List<EnhancedQuestion> currentQuestions;
    private List<QuestionResult> sessionResults;
    private int currentQuestionIndex;
    private float questionStartTime;
    private bool waitingForAnswer;
    private Target currentTarget;
    private NPCPlacement currentNPCPlacement;
    
    // Question categories with their characteristics
    private Dictionary<string, QuestionCategory> questionCategories = new Dictionary<string, QuestionCategory>
    {
        ["shapes"] = new QuestionCategory { description = "Geometric and structural forms", weight = 1.0f, isSubjective = false },
        ["temperatures"] = new QuestionCategory { description = "Thermal impressions and climate", weight = 1.0f, isSubjective = false },
        ["textures"] = new QuestionCategory { description = "Surface and material impressions", weight = 1.0f, isSubjective = true },
        ["feelings"] = new QuestionCategory { description = "Emotional and atmospheric impressions", weight = 1.2f, isSubjective = true },
        ["colors"] = new QuestionCategory { description = "Dominant color impressions", weight = 0.8f, isSubjective = true },
        ["sounds"] = new QuestionCategory { description = "Auditory impressions and noise levels", weight = 1.0f, isSubjective = true },
        ["movement"] = new QuestionCategory { description = "Motion and activity levels", weight = 1.0f, isSubjective = false },
        ["scale"] = new QuestionCategory { description = "Size and magnitude impressions", weight = 1.0f, isSubjective = false },
        ["materials"] = new QuestionCategory { description = "Substance and composition impressions", weight = 1.0f, isSubjective = false },
        ["time_period"] = new QuestionCategory { description = "Historical or temporal impressions", weight = 0.9f, isSubjective = true }
    };
    
    private void Start()
    {
        SetupUI();
    }
    
    private void SetupUI()
    {
        // Setup option buttons
        for (int i = 0; i < optionButtons.Length; i++)
        {
            int index = i; // Capture for closure
            optionButtons[i].onClick.AddListener(() => OnOptionSelected(index));
        }
        
        // Setup confidence slider
        if (confidenceSlider != null)
        {
            confidenceSlider.onValueChanged.AddListener(OnConfidenceChanged);
            confidenceSlider.value = 3; // Default to medium confidence
        }
        
        // Hide panels initially
        questionPanel.SetActive(false);
        resultsPanel.SetActive(false);
    }
    
    public void StartEnhancedQuestionSession(Target target, NPCPlacement npcPlacement = null)
    {
        currentTarget = target;
        currentNPCPlacement = npcPlacement;
        
        // Generate questions based on target analysis
        currentQuestions = GenerateQuestionsForTarget(target, npcPlacement);
        sessionResults = new List<QuestionResult>();
        currentQuestionIndex = 0;
        
        // Show question panel and start first question
        questionPanel.SetActive(true);
        resultsPanel.SetActive(false);
        
        PresentCurrentQuestion();
    }
    
    private List<EnhancedQuestion> GenerateQuestionsForTarget(Target target, NPCPlacement npcPlacement)
    {
        List<EnhancedQuestion> questions = new List<EnhancedQuestion>();
        
        // Analyze target to determine correct answers
        var analysis = AnalyzeTargetForQuestions(target);
        
        // Select 6-8 diverse question categories
        var selectedCategories = questionCategories.Keys.OrderBy(x => Random.value).Take(6).ToList();
        
        foreach (string category in selectedCategories)
        {
            var question = CreateQuestionForCategory(category, analysis, target);
            if (question != null)
            {
                questions.Add(question);
            }
        }
        
        return questions;
    }
    
    private Dictionary<string, int> AnalyzeTargetForQuestions(Target target)
    {
        var analysis = new Dictionary<string, int>();
        
        string category = target.category?.ToLower() ?? "general";
        string locationName = target.name?.ToLower() ?? "";
        float latitude = target.latitude;
        
        // Shapes analysis
        if (category == "historical")
            analysis["shapes"] = 0; // Angular/Sharp
        else if (category == "natural")
            analysis["shapes"] = locationName.Contains("mountain") ? 3 : 1; // Irregular or Curved
        else if (category == "urban")
            analysis["shapes"] = 0; // Angular/Sharp
        else
            analysis["shapes"] = 2; // Linear/Straight
        
        // Temperature analysis based on latitude
        if (Mathf.Abs(latitude) > 60)
            analysis["temperatures"] = 0; // Very Cold
        else if (Mathf.Abs(latitude) > 40)
            analysis["temperatures"] = 1; // Cool
        else if (Mathf.Abs(latitude) < 23.5f)
            analysis["temperatures"] = 3; // Very Hot
        else
            analysis["temperatures"] = 2; // Warm
        
        // Textures analysis
        if (category == "natural")
        {
            if (locationName.Contains("beach") || locationName.Contains("water"))
                analysis["textures"] = 2; // Soft/Yielding
            else if (locationName.Contains("mountain") || locationName.Contains("rock"))
                analysis["textures"] = 1; // Rough/Coarse
            else
                analysis["textures"] = 2; // Soft/Yielding
        }
        else if (category == "urban")
            analysis["textures"] = 0; // Smooth/Polished
        else if (category == "historical")
            analysis["textures"] = 1; // Rough/Coarse
        else
            analysis["textures"] = 3; // Hard/Solid
        
        // Feelings analysis
        if (category == "natural")
            analysis["feelings"] = 0; // Peaceful/Calm
        else if (category == "urban")
            analysis["feelings"] = 1; // Energetic/Busy
        else if (category == "historical")
            analysis["feelings"] = 2; // Mysterious/Unknown
        else
            analysis["feelings"] = 1; // Energetic/Busy
        
        // Colors analysis
        if (category == "natural")
        {
            if (locationName.Contains("water") || locationName.Contains("ocean"))
                analysis["colors"] = 1; // Cool Colors
            else
                analysis["colors"] = 0; // Earth Tones
        }
        else if (category == "urban")
            analysis["colors"] = 3; // Neutral
        else if (category == "historical")
            analysis["colors"] = 0; // Earth Tones
        else
            analysis["colors"] = 3; // Neutral
        
        // Sounds analysis
        if (category == "natural")
            analysis["sounds"] = locationName.Contains("park") ? 0 : 1; // Quiet or Natural
        else if (category == "urban")
            analysis["sounds"] = 3; // Mechanical/Urban
        else if (category == "historical")
            analysis["sounds"] = 2; // Human Activity
        else
            analysis["sounds"] = 1; // Natural Sounds
        
        // Movement analysis
        if (category == "urban")
            analysis["movement"] = 2; // Active/Busy
        else if (category == "natural")
            analysis["movement"] = locationName.Contains("water") ? 1 : 0; // Gentle or Static
        else
            analysis["movement"] = 1; // Gentle Movement
        
        // Scale analysis
        if (locationName.Contains("mountain") || locationName.Contains("ocean"))
            analysis["scale"] = 3; // Vast/Overwhelming
        else if (locationName.Contains("tower") || locationName.Contains("building"))
            analysis["scale"] = 2; // Large/Imposing
        else
            analysis["scale"] = 1; // Human Scale
        
        // Materials analysis
        if (category == "natural")
            analysis["materials"] = locationName.Contains("water") ? 3 : 0; // Water or Natural
        else if (category == "historical")
            analysis["materials"] = 1; // Stone/Mineral
        else if (category == "urban")
            analysis["materials"] = 2; // Metal/Manufactured
        else
            analysis["materials"] = 0; // Natural/Organic
        
        // Time period analysis
        if (category == "historical")
            analysis["time_period"] = 0; // Ancient/Historical
        else if (category == "urban")
            analysis["time_period"] = 2; // Modern/Contemporary
        else
            analysis["time_period"] = 1; // Traditional/Old
        
        return analysis;
    }
    
    private EnhancedQuestion CreateQuestionForCategory(string category, Dictionary<string, int> analysis, Target target)
    {
        var categoryInfo = questionCategories[category];
        
        string[] questionTexts = {
            "shapes: What geometric or structural impression do you sense?",
            "temperatures: What temperature or climate impression do you perceive?",
            "textures: What surface or texture impression comes to you?",
            "feelings: What emotional or atmospheric feeling do you sense?",
            "colors: What color impression is strongest?",
            "sounds: What auditory or sound impression do you perceive?",
            "movement: What sense of movement or activity do you feel?",
            "scale: What impression of size or scale do you sense?",
            "materials: What material or substance impression do you perceive?",
            "time_period: What temporal or historical impression do you sense?"
        };
        
        string[] options = GetOptionsForCategory(category);
        
        var question = new EnhancedQuestion
        {
            id = Random.Range(1000, 9999),
            category = category,
            questionText = questionTexts.FirstOrDefault(q => q.StartsWith(category))?.Substring(category.Length + 2) ?? "What impression do you sense?",
            options = options,
            correctAnswer = analysis.GetValueOrDefault(category, 0),
            weight = categoryInfo.weight,
            difficultyLevel = CalculateQuestionDifficulty(category, target),
            explanation = GenerateExplanation(category, analysis.GetValueOrDefault(category, 0), target)
        };
        
        return question;
    }
    
    private string[] GetOptionsForCategory(string category)
    {
        var optionsMap = new Dictionary<string, string[]>
        {
            ["shapes"] = new[] { "Angular/Sharp", "Curved/Rounded", "Linear/Straight", "Irregular/Organic" },
            ["temperatures"] = new[] { "Very Cold", "Cool", "Warm", "Very Hot" },
            ["textures"] = new[] { "Smooth/Polished", "Rough/Coarse", "Soft/Yielding", "Hard/Solid" },
            ["feelings"] = new[] { "Peaceful/Calm", "Energetic/Busy", "Mysterious/Unknown", "Tense/Uncomfortable" },
            ["colors"] = new[] { "Earth Tones (Brown/Tan)", "Cool Colors (Blue/Green)", "Warm Colors (Red/Orange)", "Neutral (Gray/White)" },
            ["sounds"] = new[] { "Very Quiet/Silent", "Natural Sounds", "Human Activity", "Mechanical/Urban Noise" },
            ["movement"] = new[] { "Static/Still", "Gentle Movement", "Active/Busy", "Chaotic/Turbulent" },
            ["scale"] = new[] { "Intimate/Small", "Human Scale", "Large/Imposing", "Vast/Overwhelming" },
            ["materials"] = new[] { "Natural/Organic", "Stone/Mineral", "Metal/Manufactured", "Water/Liquid" },
            ["time_period"] = new[] { "Ancient/Historical", "Traditional/Old", "Modern/Contemporary", "Futuristic/New" }
        };
        
        return optionsMap.GetValueOrDefault(category, new[] { "Option A", "Option B", "Option C", "Option D" });
    }
    
    private int CalculateQuestionDifficulty(string category, Target target)
    {
        int baseDifficulty = 1;
        
        // Increase difficulty for subjective categories
        if (questionCategories[category].isSubjective)
            baseDifficulty += 1;
        
        // Increase difficulty for ambiguous locations
        if (target.category == "general")
            baseDifficulty += 1;
        
        return Mathf.Min(5, baseDifficulty);
    }
    
    private string GenerateExplanation(string category, int correctAnswer, Target target)
    {
        string[] options = GetOptionsForCategory(category);
        string correctOption = options[correctAnswer];
        string locationName = target.name ?? "this location";
        
        return $"{locationName} typically exhibits {correctOption.ToLower()} characteristics for {category}.";
    }
    
    private void PresentCurrentQuestion()
    {
        if (currentQuestionIndex >= currentQuestions.Count)
        {
            EndQuestionSession();
            return;
        }
        
        var question = currentQuestions[currentQuestionIndex];
        
        // Update UI
        questionText.text = question.questionText;
        progressText.text = $"Question {currentQuestionIndex + 1} of {currentQuestions.Count}";
        
        // Set up options
        for (int i = 0; i < optionButtons.Length && i < question.options.Length; i++)
        {
            optionTexts[i].text = question.options[i];
            optionButtons[i].gameObject.SetActive(true);
            optionButtons[i].interactable = true;
        }
        
        // Hide unused option buttons
        for (int i = question.options.Length; i < optionButtons.Length; i++)
        {
            optionButtons[i].gameObject.SetActive(false);
        }
        
        // Reset confidence slider
        if (confidenceSlider != null)
        {
            confidenceSlider.value = 3;
            confidenceSlider.gameObject.SetActive(requireConfidenceRating);
        }
        
        // Start timing
        questionStartTime = Time.time;
        waitingForAnswer = true;
        
        StartCoroutine(UpdateQuestionTimer());
    }
    
    private System.Collections.IEnumerator UpdateQuestionTimer()
    {
        while (waitingForAnswer)
        {
            float timeRemaining = maxQuestionTime - (Time.time - questionStartTime);
            
            if (timeRemaining <= 0)
            {
                // Time's up - record as incorrect
                OnOptionSelected(-1); // -1 indicates timeout
                yield break;
            }
            
            if (timerText != null)
            {
                timerText.text = $"Time: {timeRemaining:F1}s";
            }
            
            yield return null;
        }
    }
    
    private void OnOptionSelected(int optionIndex)
    {
        if (!waitingForAnswer) return;
        
        waitingForAnswer = false;
        
        var question = currentQuestions[currentQuestionIndex];
        float responseTime = Time.time - questionStartTime;
        int confidenceLevel = requireConfidenceRating ? Mathf.RoundToInt(confidenceSlider.value) : 3;
        
        // Record result
        var result = new QuestionResult
        {
            questionId = question.id,
            playerAnswer = optionIndex,
            correctAnswer = question.correctAnswer,
            isCorrect = optionIndex == question.correctAnswer,
            category = question.category,
            weight = question.weight,
            difficultyLevel = question.difficultyLevel,
            responseTimeSeconds = responseTime,
            confidenceLevel = confidenceLevel,
            partialCredit = 0f // Could implement partial credit logic here
        };
        
        sessionResults.Add(result);
        
        // Disable buttons
        foreach (var button in optionButtons)
        {
            button.interactable = false;
        }
        
        // Show feedback briefly, then move to next question
        StartCoroutine(ShowFeedbackAndContinue(result));
    }
    
    private System.Collections.IEnumerator ShowFeedbackAndContinue(QuestionResult result)
    {
        // Highlight correct answer
        var question = currentQuestions[currentQuestionIndex];
        
        // Color code the buttons
        for (int i = 0; i < optionButtons.Length && i < question.options.Length; i++)
        {
            var colors = optionButtons[i].colors;
            
            if (i == question.correctAnswer)
            {
                colors.normalColor = Color.green;
            }
            else if (i == result.playerAnswer && !result.isCorrect)
            {
                colors.normalColor = Color.red;
            }
            
            optionButtons[i].colors = colors;
        }
        
        yield return new WaitForSeconds(2f);
        
        // Reset button colors
        foreach (var button in optionButtons)
        {
            var colors = button.colors;
            colors.normalColor = Color.white;
            button.colors = colors;
        }
        
        // Move to next question
        currentQuestionIndex++;
        PresentCurrentQuestion();
    }
    
    private void OnConfidenceChanged(float value)
    {
        if (confidenceLabel != null)
        {
            string[] confidenceLabels = { "Very Low", "Low", "Medium", "High", "Very High" };
            int index = Mathf.Clamp(Mathf.RoundToInt(value) - 1, 0, confidenceLabels.Length - 1);
            confidenceLabel.text = $"Confidence: {confidenceLabels[index]}";
        }
    }
    
    private void EndQuestionSession()
    {
        questionPanel.SetActive(false);
        
        // Calculate session score
        var sessionScore = CalculateSessionScore(sessionResults);
        
        // Show results
        ShowSessionResults(sessionScore);
        
        // Save results to player profile (if implemented)
        // SaveSessionResults(sessionScore);
    }
    
    private SessionScore CalculateSessionScore(List<QuestionResult> results)
    {
        if (results.Count == 0)
        {
            return new SessionScore
            {
                totalScore = 0f,
                weightedScore = 0f,
                accuracy = 0f,
                categoryBreakdown = new Dictionary<string, CategoryStats>(),
                psychicIndicators = new PsychicIndicators()
            };
        }
        
        float totalWeight = results.Sum(r => r.weight);
        float weightedCorrect = results.Where(r => r.isCorrect).Sum(r => r.weight);
        
        float accuracy = (float)results.Count(r => r.isCorrect) / results.Count * 100f;
        float weightedAccuracy = totalWeight > 0 ? (weightedCorrect / totalWeight) * 100f : 0f;
        
        // Category breakdown
        var categoryBreakdown = new Dictionary<string, CategoryStats>();
        foreach (var group in results.GroupBy(r => r.category))
        {
            var categoryResults = group.ToList();
            categoryBreakdown[group.Key] = new CategoryStats
            {
                total = categoryResults.Count,
                correct = categoryResults.Count(r => r.isCorrect),
                accuracy = (float)categoryResults.Count(r => r.isCorrect) / categoryResults.Count * 100f,
                weightedAccuracy = categoryResults.Sum(r => r.weight) > 0 ? 
                    (categoryResults.Where(r => r.isCorrect).Sum(r => r.weight) / categoryResults.Sum(r => r.weight)) * 100f : 0f
            };
        }
        
        // Psychic indicators
        var psychicIndicators = CalculatePsychicIndicators(results);
        
        // Bonuses
        float consistencyBonus = CalculateConsistencyBonus(categoryBreakdown);
        float difficultyBonus = results.Where(r => r.isCorrect).Sum(r => (r.difficultyLevel - 1) * 2f);
        
        float totalScore = weightedAccuracy + consistencyBonus + difficultyBonus;
        
        return new SessionScore
        {
            totalScore = totalScore,
            weightedScore = weightedAccuracy,
            accuracy = accuracy,
            baseScore = accuracy,
            consistencyBonus = consistencyBonus,
            difficultyBonus = difficultyBonus,
            categoryBreakdown = categoryBreakdown,
            psychicIndicators = psychicIndicators
        };
    }
    
    private PsychicIndicators CalculatePsychicIndicators(List<QuestionResult> results)
    {
        var indicators = new PsychicIndicators();
        
        // Response time analysis
        var correctTimes = results.Where(r => r.isCorrect).Select(r => r.responseTimeSeconds).ToList();
        var incorrectTimes = results.Where(r => !r.isCorrect).Select(r => r.responseTimeSeconds).ToList();
        
        if (correctTimes.Any() && incorrectTimes.Any())
        {
            float avgCorrectTime = correctTimes.Average();
            float avgIncorrectTime = incorrectTimes.Average();
            indicators.intuitiveResponseRatio = avgCorrectTime > 0 ? avgIncorrectTime / avgCorrectTime : 1f;
        }
        
        // Confidence correlation
        var correctConfidence = results.Where(r => r.isCorrect).Select(r => r.confidenceLevel).ToList();
        var incorrectConfidence = results.Where(r => !r.isCorrect).Select(r => r.confidenceLevel).ToList();
        
        if (correctConfidence.Any() && incorrectConfidence.Any())
        {
            float avgCorrectConf = correctConfidence.Average();
            float avgIncorrectConf = incorrectConfidence.Average();
            indicators.confidenceAccuracyCorrelation = avgIncorrectConf > 0 ? avgCorrectConf / avgIncorrectConf : 1f;
        }
        
        // Subjective accuracy
        string[] subjectiveCategories = { "feelings", "sounds", "time_period", "textures" };
        var subjectiveResults = results.Where(r => subjectiveCategories.Contains(r.category)).ToList();
        if (subjectiveResults.Any())
        {
            indicators.subjectiveAccuracy = (float)subjectiveResults.Count(r => r.isCorrect) / subjectiveResults.Count * 100f;
        }
        
        // Pattern avoidance
        var answerPattern = results.Select(r => r.playerAnswer).ToList();
        indicators.patternAvoidance = CalculatePatternAvoidance(answerPattern);
        
        return indicators;
    }
    
    private float CalculateConsistencyBonus(Dictionary<string, CategoryStats> categoryBreakdown)
    {
        if (categoryBreakdown.Count < 2) return 0f;
        
        var accuracies = categoryBreakdown.Values.Select(s => s.weightedAccuracy).ToList();
        float mean = accuracies.Average();
        float variance = accuracies.Sum(acc => Mathf.Pow(acc - mean, 2)) / accuracies.Count;
        float stdDev = Mathf.Sqrt(variance);
        
        return Mathf.Max(0f, 10f - (stdDev / 10f));
    }
    
    private float CalculatePatternAvoidance(List<int> answerSequence)
    {
        if (answerSequence.Count < 3) return 50f;
        
        float penalties = 0f;
        
        // All same answer
        if (answerSequence.Distinct().Count() == 1)
            penalties += 30f;
        
        // Simple alternating
        if (answerSequence.Count >= 4)
        {
            bool alternating = true;
            for (int i = 0; i < answerSequence.Count - 1; i++)
            {
                if (answerSequence[i] == answerSequence[i + 1])
                {
                    alternating = false;
                    break;
                }
            }
            if (alternating) penalties += 20f;
        }
        
        return Mathf.Max(0f, 100f - penalties);
    }
    
    private void ShowSessionResults(SessionScore score)
    {
        resultsPanel.SetActive(true);
        
        // Update score displays
        if (totalScoreText != null)
            totalScoreText.text = $"Total Score: {score.totalScore:F1}";
        
        if (accuracyText != null)
            accuracyText.text = $"Accuracy: {score.accuracy:F1}%";
        
        if (psychicScoreText != null)
        {
            float psychicScore = CalculatePsychicGiftScore(score);
            psychicScoreText.text = $"Psychic Potential: {psychicScore:F1}%";
        }
        
        // Show category breakdown
        ShowCategoryBreakdown(score.categoryBreakdown);
    }
    
    private void ShowCategoryBreakdown(Dictionary<string, CategoryStats> breakdown)
    {
        if (categoryBreakdownParent == null || categoryStatsPrefab == null) return;
        
        // Clear existing breakdown
        foreach (Transform child in categoryBreakdownParent)
        {
            Destroy(child.gameObject);
        }
        
        // Create breakdown items
        foreach (var kvp in breakdown)
        {
            GameObject item = Instantiate(categoryStatsPrefab, categoryBreakdownParent);
            
            // Assuming the prefab has TextMeshPro components for category name and stats
            var texts = item.GetComponentsInChildren<TextMeshProUGUI>();
            if (texts.Length >= 2)
            {
                texts[0].text = kvp.Key.ToUpper();
                texts[1].text = $"{kvp.Value.accuracy:F0}% ({kvp.Value.correct}/{kvp.Value.total})";
            }
        }
    }
    
    private float CalculatePsychicGiftScore(SessionScore score)
    {
        float baseScore = score.accuracy;
        float consistencyFactor = score.consistencyBonus / 10f;
        float subjectiveBonus = Mathf.Max(0f, score.psychicIndicators.subjectiveAccuracy - 50f);
        float patternBonus = (score.psychicIndicators.patternAvoidance - 50f) / 5f;
        
        return Mathf.Clamp(baseScore + consistencyFactor + subjectiveBonus + patternBonus, 0f, 100f);
    }
}

[System.Serializable]
public class QuestionCategory
{
    public string description;
    public float weight;
    public bool isSubjective;
}

