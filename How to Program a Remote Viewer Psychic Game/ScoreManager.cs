using UnityEngine;

public class ScoreManager : MonoBehaviour
{
    [Header("Score Settings")]
    public int currentScore = 0;
    public int totalSessions = 0;
    public float overallAccuracy = 0f;
    
    [Header("Session Stats")]
    public int correctAnswersThisSession = 0;
    public float sessionAccuracy = 0f;
    
    // Player performance tracking for psychic gift identification
    private float[] recentAccuracies = new float[10]; // Track last 10 sessions
    private int sessionIndex = 0;
    
    public void Initialize()
    {
        LoadPlayerData();
    }
    
    public void AddScore(int points)
    {
        currentScore += points;
        UpdateUI();
    }
    
    public void RecordSessionResult(float accuracy, int correctAnswers)
    {
        sessionAccuracy = accuracy;
        correctAnswersThisSession = correctAnswers;
        totalSessions++;
        
        // Update overall accuracy
        RecalculateOverallAccuracy(accuracy);
        
        // Track for psychic gift identification
        TrackPerformance(accuracy);
        
        // Save progress
        SavePlayerData();
        
        UpdateUI();
    }
    
    private void RecalculateOverallAccuracy(float newAccuracy)
    {
        // Simple running average - in a full implementation, this could be more sophisticated
        overallAccuracy = ((overallAccuracy * (totalSessions - 1)) + newAccuracy) / totalSessions;
    }
    
    private void TrackPerformance(float accuracy)
    {
        recentAccuracies[sessionIndex % recentAccuracies.Length] = accuracy;
        sessionIndex++;
        
        // Check for consistently high performance (potential psychic gift)
        if (sessionIndex >= recentAccuracies.Length)
        {
            CheckForPsychicGift();
        }
    }
    
    private void CheckForPsychicGift()
    {
        float averageRecent = 0f;
        for (int i = 0; i < recentAccuracies.Length; i++)
        {
            averageRecent += recentAccuracies[i];
        }
        averageRecent /= recentAccuracies.Length;
        
        // If player consistently scores above 70% accuracy, they might have a gift
        if (averageRecent > 0.7f)
        {
            Debug.Log("Potential psychic gift detected! Average accuracy: " + (averageRecent * 100f) + "%");
            // In a full implementation, this would trigger special recognition or opportunities
        }
    }
    
    private void UpdateUI()
    {
        if (GameManager.Instance.uiManager != null)
        {
            GameManager.Instance.uiManager.UpdateScore(currentScore);
        }
    }
    
    private void SavePlayerData()
    {
        PlayerPrefs.SetInt("CurrentScore", currentScore);
        PlayerPrefs.SetInt("TotalSessions", totalSessions);
        PlayerPrefs.SetFloat("OverallAccuracy", overallAccuracy);
        PlayerPrefs.Save();
    }
    
    private void LoadPlayerData()
    {
        currentScore = PlayerPrefs.GetInt("CurrentScore", 0);
        totalSessions = PlayerPrefs.GetInt("TotalSessions", 0);
        overallAccuracy = PlayerPrefs.GetFloat("OverallAccuracy", 0f);
    }
    
    // Public methods for accessing player stats
    public float GetOverallAccuracy() { return overallAccuracy; }
    public int GetTotalSessions() { return totalSessions; }
    public int GetCurrentScore() { return currentScore; }
}

