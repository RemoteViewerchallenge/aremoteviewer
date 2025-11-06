using UnityEngine;
using UnityEngine.SceneManagement;

public class GameManager : MonoBehaviour
{
    public static GameManager Instance;
    
    [Header("Game Settings")]
    public float sessionDuration = 60f;
    public int questionsPerSession = 5;
    
    [Header("Managers")]
    public RemoteViewingSession rvSession;
    public QuestionManager questionManager;
    public ScoreManager scoreManager;
    public UIManager uiManager;
    
    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    private void Start()
    {
        InitializeGame();
    }
    
    private void InitializeGame()
    {
        // Initialize all managers
        if (scoreManager != null)
            scoreManager.Initialize();
        
        if (uiManager != null)
            uiManager.Initialize();
    }
    
    public void StartNewSession()
    {
        if (rvSession != null)
        {
            rvSession.StartSession();
        }
    }
    
    public void LoadMainMenu()
    {
        SceneManager.LoadScene("MainMenu");
    }
    
    public void LoadGameScene()
    {
        SceneManager.LoadScene("MainGame");
    }
}

