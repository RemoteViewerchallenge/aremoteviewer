using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class UIManager : MonoBehaviour
{
    [Header("Main Game UI")]
    public TextMeshProUGUI coordinatesText;
    public TextMeshProUGUI instructionsText;
    public TextMeshProUGUI timerText;
    public TextMeshProUGUI scoreText;
    public TextMeshProUGUI questionText;
    public Button[] optionButtons;
    public Button nextSessionButton;
    public GameObject questionPanel;
    
    [Header("Feedback")]
    public GameObject feedbackPanel;
    public TextMeshProUGUI feedbackText;
    
    private Question currentQuestion;
    
    public void Initialize()
    {
        // Initialize UI elements
        if (questionPanel != null)
            questionPanel.SetActive(false);
            
        if (feedbackPanel != null)
            feedbackPanel.SetActive(false);
            
        if (nextSessionButton != null)
        {
            nextSessionButton.gameObject.SetActive(false);
            nextSessionButton.onClick.AddListener(() => GameManager.Instance.StartNewSession());
        }
        
        // Set up option button listeners
        for (int i = 0; i < optionButtons.Length; i++)
        {
            int optionIndex = i; // Capture for closure
            optionButtons[i].onClick.AddListener(() => OnOptionSelected(optionIndex));
        }
    }
    
    public void DisplayCoordinates(float latitude, float longitude)
    {
        if (coordinatesText != null)
        {
            coordinatesText.text = $"Target Coordinates:\nLat: {latitude:F4}°\nLon: {longitude:F4}°";
        }
    }
    
    public void ShowInstructions(string instruction)
    {
        if (instructionsText != null)
        {
            instructionsText.text = instruction;
        }
    }
    
    public void DisplayQuestion(Question question)
    {
        currentQuestion = question;
        
        if (questionPanel != null)
            questionPanel.SetActive(true);
            
        if (questionText != null)
            questionText.text = question.questionText;
            
        // Set up option buttons
        for (int i = 0; i < optionButtons.Length && i < question.options.Length; i++)
        {
            optionButtons[i].gameObject.SetActive(true);
            TextMeshProUGUI buttonText = optionButtons[i].GetComponentInChildren<TextMeshProUGUI>();
            if (buttonText != null)
                buttonText.text = question.options[i];
        }
        
        // Hide unused option buttons
        for (int i = question.options.Length; i < optionButtons.Length; i++)
        {
            optionButtons[i].gameObject.SetActive(false);
        }
    }
    
    private void OnOptionSelected(int optionIndex)
    {
        // Disable all option buttons to prevent multiple selections
        foreach (Button button in optionButtons)
        {
            button.interactable = false;
        }
        
        // Send answer to question manager
        GameManager.Instance.questionManager.AnswerQuestion(optionIndex);
    }
    
    public void ShowAnswerFeedback(bool isCorrect)
    {
        if (feedbackPanel != null && feedbackText != null)
        {
            feedbackPanel.SetActive(true);
            feedbackText.text = isCorrect ? "Correct!" : "Incorrect";
            feedbackText.color = isCorrect ? Color.green : Color.red;
            
            // Hide feedback after a delay
            Invoke("HideFeedback", 1.5f);
        }
        
        // Re-enable option buttons for next question
        foreach (Button button in optionButtons)
        {
            button.interactable = true;
        }
    }
    
    private void HideFeedback()
    {
        if (feedbackPanel != null)
            feedbackPanel.SetActive(false);
    }
    
    public void UpdateScore(int score)
    {
        if (scoreText != null)
        {
            scoreText.text = $"Score: {score}";
        }
    }
    
    public void ShowSessionComplete()
    {
        if (questionPanel != null)
            questionPanel.SetActive(false);
            
        if (instructionsText != null)
            instructionsText.text = "Session Complete! Review your performance.";
            
        if (nextSessionButton != null)
            nextSessionButton.gameObject.SetActive(true);
    }
    
    public void UpdateTimer(float timeRemaining)
    {
        if (timerText != null)
        {
            int minutes = Mathf.FloorToInt(timeRemaining / 60);
            int seconds = Mathf.FloorToInt(timeRemaining % 60);
            timerText.text = $"Time: {minutes:00}:{seconds:00}";
        }
    }
}

