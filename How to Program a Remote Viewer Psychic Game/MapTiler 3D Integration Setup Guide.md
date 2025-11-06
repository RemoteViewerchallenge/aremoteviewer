# MapTiler 3D Integration Setup Guide

## Step 1: Get Required API Keys

### Cesium Ion Account
1. Go to [https://cesium.com/ion/](https://cesium.com/ion/)
2. Create a free account
3. Go to "Access Tokens" in your dashboard
4. Copy your default access token

### MapTiler Account
1. Go to [https://www.maptiler.com/](https://www.maptiler.com/)
2. Create a free account (includes 100,000 free map loads per month)
3. Go to "Account" → "Keys"
4. Copy your API key

## Step 2: Unity Scene Setup

### Add Cesium Components to Scene
1. In your MainGame scene, create an empty GameObject named "CesiumWorld"
2. Add the CesiumSetupManager script to this GameObject
3. Create another empty GameObject named "MapManager" 
4. Add the MapManager script to this GameObject
5. Create another empty GameObject named "RevealManager"
6. Add the RevealPhaseManager script to this GameObject

### Configure the Scripts
1. In CesiumSetupManager, paste your API keys in the inspector
2. In MapManager, assign references to:
   - CesiumGeoreference (will be created automatically)
   - Main Camera
3. In RevealPhaseManager, create UI elements for:
   - Reveal Panel (parent GameObject)
   - Zoom In/Out buttons
   - Reset View button
   - Continue button
   - Photo overlay (RawImage component)

## Step 3: Update Existing Scripts

### Modify QuestionManager.cs
Add this method to trigger the reveal phase:

```csharp
private void EndQuestionSession()
{
    // Calculate session score
    float accuracy = (float)correctAnswers / currentQuestions.Count;
    GameManager.Instance.scoreManager.RecordSessionResult(accuracy, correctAnswers);
    
    // Start reveal phase instead of immediately ending session
    RevealPhaseManager revealManager = FindObjectOfType<RevealPhaseManager>();
    if (revealManager != null)
    {
        revealManager.OnQuestionsComplete(currentTarget);
    }
    else
    {
        // Fallback to original behavior
        GameManager.Instance.rvSession.EndSession();
    }
}
```

### Update GameManager.cs
Add reference to MapManager:

```csharp
[Header("Managers")]
public MapManager mapManager;
// ... other managers

private void InitializeGame()
{
    // Initialize all managers
    if (mapManager != null)
        mapManager.Initialize();
    // ... other initializations
}
```

## Step 4: Testing the Integration

1. Play the scene in Unity
2. Start a remote viewing session
3. Answer the questions
4. Watch the dramatic fly-to reveal sequence
5. Use zoom controls to explore the 3D location
6. Compare the revealed location with your initial impressions

## Troubleshooting

### Common Issues:
- **Black screen**: Check that Cesium ion token is valid
- **No 3D terrain**: Verify internet connection and API keys
- **Camera not moving**: Ensure CesiumCameraController is attached to main camera
- **Performance issues**: Reduce terrain detail or use lower quality settings

### Performance Optimization:
- Adjust LOD (Level of Detail) settings in Cesium components
- Limit maximum zoom levels
- Use frustum culling
- Consider mobile-specific optimizations for Android builds

