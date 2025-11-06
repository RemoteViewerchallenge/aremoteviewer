using UnityEngine;
using System.Collections.Generic;

[System.Serializable]
public class Question
{
    public string questionText;
    public string[] options;
    public int correctAnswerIndex;
    public string category; // e.g., "color", "shape", "environment", "emotion"
}

public class QuestionManager : MonoBehaviour
{
    [Header("Question Settings")]
    public int questionsPerSession = 5;
    
    private List<Question> currentQuestions;
    private int currentQuestionIndex = 0;
    private Target currentTarget;
    private int correctAnswers = 0;
    
    // Sample questions - in a full game, these would be dynamically generated based on target
    private Question[] sampleQuestions = {
        new Question {
            questionText = "What is the predominant environment type?",
            options = new string[] { "Urban", "Rural", "Natural", "Industrial" },
            correctAnswerIndex = 0,
            category = "environment"
        },
        new Question {
            questionText = "What is the general feeling of this location?",
            options = new string[] { "Peaceful", "Busy", "Mysterious", "Dangerous" },
            correctAnswerIndex = 1,
            category = "emotion"
        },
        new Question {
            questionText = "What type of structure do you sense?",
            options = new string[] { "Building", "Bridge", "Tower", "Natural formation" },
            correctAnswerIndex = 2,
            category = "structure"
        },
        new Question {
            questionText = "What is the primary color impression?",
            options = new string[] { "Brown/Earth", "Blue/Water", "Green/Nature", "Gray/Metal" },
            correctAnswerIndex = 3,
            category = "color"
        },
        new Question {
            questionText = "What kind of activity level do you perceive?",
            options = new string[] { "Very quiet", "Moderate activity", "Very busy", "Abandoned" },
            correctAnswerIndex = 2,
            category = "activity"
        }
    };
    
    public void StartQuestions(Target target)
    {
        currentTarget = target;
        currentQuestionIndex = 0;
        correctAnswers = 0;
        
        // Select random questions for this session
        SelectQuestionsForSession();
        
        // Start with first question
        PresentCurrentQuestion();
    }
    
    private void SelectQuestionsForSession()
    {
        currentQuestions = new List<Question>();
        
        // For now, just take the first few questions
        // In a full implementation, this would be more sophisticated
        for (int i = 0; i < Mathf.Min(questionsPerSession, sampleQuestions.Length); i++)
        {
            currentQuestions.Add(sampleQuestions[i]);
        }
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
            // All questions answered
            EndQuestionSession();
        }
    }
    
    public void AnswerQuestion(int selectedOption)
    {
        Question currentQuestion = currentQuestions[currentQuestionIndex];
        
        bool isCorrect = selectedOption == currentQuestion.correctAnswerIndex;
        if (isCorrect)
        {
            correctAnswers++;
            GameManager.Instance.scoreManager.AddScore(10); // 10 points per correct answer
        }
        
        // Show feedback
        GameManager.Instance.uiManager.ShowAnswerFeedback(isCorrect);
        
        // Move to next question after a brief delay
        currentQuestionIndex++;
        Invoke("PresentCurrentQuestion", 1.5f);
    }
    
    private void EndQuestionSession()
    {
        // Calculate session score
        float accuracy = (float)correctAnswers / currentQuestions.Count;
        GameManager.Instance.scoreManager.RecordSessionResult(accuracy, correctAnswers);
        
        // End the remote viewing session
        GameManager.Instance.rvSession.EndSession();
    }
}

