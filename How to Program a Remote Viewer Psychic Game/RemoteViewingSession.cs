using UnityEngine;
using System.Collections;

[System.Serializable]
public class Target
{
    public string name;
    public float latitude;
    public float longitude;
    public string description;
    public string correctAnswer;
}

public class RemoteViewingSession : MonoBehaviour
{
    [Header("Session Settings")]
    public float accessPeriod = 1f; // Brief access period as per CIA document
    public float questionDelay = 2f;
    
    [Header("Current Session")]
    public Target currentTarget;
    public bool sessionActive = false;
    public float sessionTimer;
    
    // Sample targets - in a full game, these would be loaded from a database
    private Target[] sampleTargets = {
        new Target { 
            name = "Eiffel Tower", 
            latitude = 48.8584f, 
            longitude = 2.2945f, 
            description = "Famous iron tower in Paris",
            correctAnswer = "Urban landmark"
        },
        new Target { 
            name = "Grand Canyon", 
            latitude = 36.1069f, 
            longitude = -112.1129f, 
            description = "Natural canyon formation",
            correctAnswer = "Natural formation"
        },
        new Target { 
            name = "Tokyo Station", 
            latitude = 35.6812f, 
            longitude = 139.7671f, 
            description = "Busy railway station",
            correctAnswer = "Transportation hub"
        }
    };
    
    public void StartSession()
    {
        if (sessionActive) return;
        
        sessionActive = true;
        SelectRandomTarget();
        StartCoroutine(SessionFlow());
    }
    
    private void SelectRandomTarget()
    {
        int randomIndex = Random.Range(0, sampleTargets.Length);
        currentTarget = sampleTargets[randomIndex];
    }
    
    private IEnumerator SessionFlow()
    {
        // Phase 1: Display coordinates (Access phase)
        GameManager.Instance.uiManager.DisplayCoordinates(currentTarget.latitude, currentTarget.longitude);
        GameManager.Instance.uiManager.ShowInstructions("Focus on these coordinates. What do you perceive?");
        
        // Brief access period
        yield return new WaitForSeconds(accessPeriod);
        
        // Phase 2: Mental focus period
        GameManager.Instance.uiManager.ShowInstructions("Take a moment to form your impressions...");
        yield return new WaitForSeconds(questionDelay);
        
        // Phase 3: Present questions
        GameManager.Instance.questionManager.StartQuestions(currentTarget);
    }
    
    public void EndSession()
    {
        sessionActive = false;
        // This will be called when all questions are answered
        GameManager.Instance.uiManager.ShowSessionComplete();
    }
}

