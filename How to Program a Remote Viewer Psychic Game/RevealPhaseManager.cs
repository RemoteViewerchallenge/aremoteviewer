using UnityEngine;
using UnityEngine.UI;

public class RevealPhaseManager : MonoBehaviour
{
    [Header("Reveal UI")]
    public GameObject revealPanel;
    public Button zoomInButton;
    public Button zoomOutButton;
    public Button resetViewButton;
    public Button continueButton;
    public RawImage photoOverlay;
    
    [Header("Photo Overlay Settings")]
    public float overlayAlpha = 0.7f;
    public Vector2 overlaySize = new Vector2(300, 200);
    
    private MapManager mapManager;
    private Target currentTarget;
    private Texture2D targetPhoto;
    
    private void Start()
    {
        mapManager = FindObjectOfType<MapManager>();
        
        // Set up button listeners
        if (zoomInButton != null)
            zoomInButton.onClick.AddListener(() => mapManager.ZoomIn());
            
        if (zoomOutButton != null)
            zoomOutButton.onClick.AddListener(() => mapManager.ZoomOut());
            
        if (resetViewButton != null)
            resetViewButton.onClick.AddListener(() => mapManager.ResetToGlobalView());
            
        if (continueButton != null)
            continueButton.onClick.AddListener(EndRevealPhase);
        
        // Hide reveal panel initially
        if (revealPanel != null)
            revealPanel.SetActive(false);
    }
    
    public void StartRevealPhase(Target target)
    {
        currentTarget = target;
        
        // Show reveal UI
        if (revealPanel != null)
            revealPanel.SetActive(true);
        
        // Load target photo (in a full implementation, this would load from resources)
        LoadTargetPhoto(target.name);
        
        // Start the map reveal
        mapManager.TriggerReveal(target);
        
        // Update UI instructions
        GameManager.Instance.uiManager.ShowInstructions("Revealing target location...");
    }
    
    private void LoadTargetPhoto(string targetName)
    {
        // In a full implementation, this would load the actual photo from resources
        // For now, we'll create a placeholder
        
        // This is where you would load the actual target photo:
        // targetPhoto = Resources.Load<Texture2D>($"TargetPhotos/{targetName}");
        
        // For demonstration, we'll just show a colored rectangle
        CreatePlaceholderPhoto();
        
        if (photoOverlay != null && targetPhoto != null)
        {
            photoOverlay.texture = targetPhoto;
            photoOverlay.color = new Color(1f, 1f, 1f, overlayAlpha);
            
            // Position the overlay (you might want to make this configurable)
            RectTransform overlayRect = photoOverlay.GetComponent<RectTransform>();
            if (overlayRect != null)
            {
                overlayRect.sizeDelta = overlaySize;
                overlayRect.anchoredPosition = new Vector2(-200, 150); // Top-left corner
            }
        }
    }
    
    private void CreatePlaceholderPhoto()
    {
        // Create a simple colored texture as placeholder
        targetPhoto = new Texture2D(256, 256);
        Color[] colors = new Color[256 * 256];
        
        // Create a simple pattern based on target name
        Color baseColor = GetColorForTarget(currentTarget.name);
        
        for (int i = 0; i < colors.Length; i++)
        {
            colors[i] = baseColor;
        }
        
        targetPhoto.SetPixels(colors);
        targetPhoto.Apply();
    }
    
    private Color GetColorForTarget(string targetName)
    {
        // Simple color assignment based on target name
        switch (targetName.ToLower())
        {
            case "eiffel tower":
                return new Color(0.8f, 0.7f, 0.5f); // Brownish for iron
            case "grand canyon":
                return new Color(0.9f, 0.6f, 0.4f); // Orange-red for rock
            case "tokyo station":
                return new Color(0.6f, 0.6f, 0.7f); // Gray for urban
            default:
                return Color.gray;
        }
    }
    
    public void TogglePhotoOverlay()
    {
        if (photoOverlay != null)
        {
            photoOverlay.gameObject.SetActive(!photoOverlay.gameObject.activeSelf);
        }
    }
    
    public void AdjustOverlayAlpha(float alpha)
    {
        overlayAlpha = Mathf.Clamp01(alpha);
        if (photoOverlay != null)
        {
            Color currentColor = photoOverlay.color;
            photoOverlay.color = new Color(currentColor.r, currentColor.g, currentColor.b, overlayAlpha);
        }
    }
    
    private void EndRevealPhase()
    {
        // Hide reveal UI
        if (revealPanel != null)
            revealPanel.SetActive(false);
        
        // Reset map to global view
        mapManager.ResetToGlobalView();
        
        // Show session complete UI
        GameManager.Instance.uiManager.ShowSessionComplete();
        
        // Clean up
        if (targetPhoto != null)
        {
            Destroy(targetPhoto);
            targetPhoto = null;
        }
    }
    
    // Method to be called from QuestionManager when all questions are answered
    public void OnQuestionsComplete(Target target)
    {
        StartRevealPhase(target);
    }
}

