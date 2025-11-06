# Unity Integration Guide for Target Data

## Overview
This guide explains how to integrate the collected target data into your Unity remote viewer game.

## Step 1: Prepare Unity Project

### Create StreamingAssets Folder
1. In your Unity project, create a folder called `StreamingAssets` in the `Assets` directory
2. Copy the following files into `StreamingAssets`:
   - `unity_targets.json`
   - `psychic_detective_targets.json`
   - `corporate_psychic_targets.json`
   - `cia_operative_targets.json`
   - `psychic_astronaut_targets.json`

### Update Target Data Structure

Replace your existing `Target` class with this enhanced version:

```csharp
[System.Serializable]
public class Target
{
    public int id;
    public string name;
    public float latitude;
    public float longitude;
    public float altitude;
    public string country;
    public string region;
    public string city;
    public string category;
    public int difficulty_level;
    public string photo_url;
    public string photo_local_path;
    public string description;
    public string source;
    public string license;
    public string attribution;
    public Question[] questions;
}

[System.Serializable]
public class Question
{
    public int id;
    public string questionText;
    public string questionType;
    public string[] options;
    public int correctAnswer;
}

[System.Serializable]
public class TargetDatabase
{
    public Target[] targets;
}
```

## Step 2: Create Target Loader Script

```csharp
using UnityEngine;
using System.IO;
using System.Collections.Generic;

public class TargetLoader : MonoBehaviour
{
    [Header("Target Database")]
    public TargetDatabase allTargets;
    public Dictionary<string, TargetDatabase> careerModeTargets;
    
    private void Start()
    {
        LoadAllTargets();
        LoadCareerModeTargets();
    }
    
    private void LoadAllTargets()
    {
        string filePath = Path.Combine(Application.streamingAssetsPath, "unity_targets.json");
        
        if (File.Exists(filePath))
        {
            string jsonContent = File.ReadAllText(filePath);
            allTargets = JsonUtility.FromJson<TargetDatabase>("{\"targets\":" + jsonContent + "}");
            Debug.Log($"Loaded {allTargets.targets.Length} targets from database");
        }
        else
        {
            Debug.LogError("Target database file not found: " + filePath);
        }
    }
    
    private void LoadCareerModeTargets()
    {
        careerModeTargets = new Dictionary<string, TargetDatabase>();
        
        string[] careerModes = { "psychic_detective", "corporate_psychic", "cia_operative", "psychic_astronaut" };
        
        foreach (string careerMode in careerModes)
        {
            string filePath = Path.Combine(Application.streamingAssetsPath, $"{careerMode}_targets.json");
            
            if (File.Exists(filePath))
            {
                string jsonContent = File.ReadAllText(filePath);
                var careerData = JsonUtility.FromJson<CareerModeData>(jsonContent);
                careerModeTargets[careerMode] = new TargetDatabase { targets = careerData.targets };
                Debug.Log($"Loaded {careerData.targets.Length} targets for {careerMode}");
            }
        }
    }
    
    public Target GetRandomTarget(string category = null, int difficultyLevel = 0)
    {
        if (allTargets == null || allTargets.targets.Length == 0)
            return null;
        
        List<Target> filteredTargets = new List<Target>();
        
        foreach (Target target in allTargets.targets)
        {
            bool matches = true;
            
            if (!string.IsNullOrEmpty(category) && target.category != category)
                matches = false;
            
            if (difficultyLevel > 0 && target.difficulty_level != difficultyLevel)
                matches = false;
            
            if (matches)
                filteredTargets.Add(target);
        }
        
        if (filteredTargets.Count == 0)
            return allTargets.targets[Random.Range(0, allTargets.targets.Length)];
        
        return filteredTargets[Random.Range(0, filteredTargets.Count)];
    }
    
    public Target GetCareerModeTarget(string careerMode)
    {
        if (careerModeTargets.ContainsKey(careerMode))
        {
            var targets = careerModeTargets[careerMode].targets;
            if (targets.Length > 0)
                return targets[Random.Range(0, targets.Length)];
        }
        
        return GetRandomTarget(); // Fallback to general targets
    }
}

[System.Serializable]
public class CareerModeData
{
    public string career_mode;
    public string description;
    public Target[] targets;
}
```

## Step 3: Update Existing Scripts

### Update RemoteViewingSession.cs

```csharp
public class RemoteViewingSession : MonoBehaviour
{
    [Header("Target Loading")]
    public TargetLoader targetLoader;
    
    // Remove the hardcoded sampleTargets array
    
    private void SelectRandomTarget()
    {
        // Get target based on current game mode
        string currentCareerMode = GameManager.Instance.GetCurrentCareerMode();
        
        if (!string.IsNullOrEmpty(currentCareerMode))
        {
            currentTarget = targetLoader.GetCareerModeTarget(currentCareerMode);
        }
        else
        {
            currentTarget = targetLoader.GetRandomTarget();
        }
        
        if (currentTarget == null)
        {
            Debug.LogError("No target available!");
            return;
        }
        
        Debug.Log($"Selected target: {currentTarget.name} at {currentTarget.latitude}, {currentTarget.longitude}");
    }
}
```

### Update QuestionManager.cs

```csharp
public class QuestionManager : MonoBehaviour
{
    public void StartQuestions(Target target)
    {
        currentTarget = target;
        currentQuestionIndex = 0;
        correctAnswers = 0;
        
        // Use questions from the target data instead of hardcoded questions
        currentQuestions = new List<Question>(target.questions);
        
        if (currentQuestions.Count == 0)
        {
            Debug.LogWarning($"No questions available for target: {target.name}");
            // Generate fallback questions or end session
            EndQuestionSession();
            return;
        }
        
        // Start with first question
        PresentCurrentQuestion();
    }
    
    private void PresentCurrentQuestion()
    {
        if (currentQuestionIndex < currentQuestions.Count)
        {
            Question currentQuestion = currentQuestions[currentQuestionIndex];
            GameManager.Instance.uiManager.DisplayQuestion(currentQuestion);
        }
        else
        {
            EndQuestionSession();
        }
    }
}
```

## Step 4: Add Career Mode Support

### Update GameManager.cs

```csharp
public class GameManager : MonoBehaviour
{
    [Header("Career Mode")]
    public string currentCareerMode = "";
    
    public void SetCareerMode(string careerMode)
    {
        currentCareerMode = careerMode;
        Debug.Log($"Career mode set to: {careerMode}");
    }
    
    public string GetCurrentCareerMode()
    {
        return currentCareerMode;
    }
    
    public void StartCareerModeSession(string careerMode)
    {
        SetCareerMode(careerMode);
        StartNewSession();
    }
}
```

## Step 5: Testing the Integration

1. **Build and Test**: Build your Unity project and test that targets load correctly
2. **Verify Data**: Check that coordinates, questions, and images are working
3. **Test Career Modes**: Ensure each career mode loads appropriate targets
4. **Performance Check**: Monitor loading times and memory usage

## Step 6: Continuous Data Updates

### Automated Updates
Create a system to periodically update your target database:

1. Run the data collection scripts weekly
2. Export new `unity_targets.json` file
3. Replace the file in your Unity project
4. Test and deploy updates

### Quality Monitoring
- Track which targets perform well/poorly
- Remove or improve low-quality targets
- Add new targets based on player feedback

## Troubleshooting

### Common Issues:
- **File not found**: Ensure JSON files are in StreamingAssets folder
- **JSON parsing errors**: Validate JSON format using online tools
- **Missing images**: Check photo URLs are accessible
- **Performance issues**: Consider loading targets in batches for large datasets

### Debug Tips:
- Use Unity's Console to check loading messages
- Verify file paths with `Application.streamingAssetsPath`
- Test with small datasets first
- Monitor memory usage during target loading

