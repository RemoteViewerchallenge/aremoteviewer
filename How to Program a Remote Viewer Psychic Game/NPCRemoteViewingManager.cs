using UnityEngine;
using System.Collections.Generic;

[System.Serializable]
public class NPC
{
    public string id;
    public string name;
    public string gender;
    public string age_group;
    public string ethnicity;
    public string build;
    public string hair_color;
    public string hair_style;
    public string eye_color;
    public string clothing_style;
    public string clothing_color;
    public int height;
    public string[] distinctive_features;
    public string description;
    public string portrait_path;
}

[System.Serializable]
public class NPCPlacement
{
    public int id;
    public string npc_id;
    public int target_id;
    public string photo_with_npc_path;
    public int npc_x_coordinate;
    public int npc_y_coordinate;
    public string placement_description;
    public float latitude;
    public float longitude;
    public string location_name;
    public string country;
}

[System.Serializable]
public class RemoteViewingTarget
{
    public NPC npc;
    public NPCPlacement placement;
    public Texture2D npc_portrait;
}

public class NPCRemoteViewingManager : MonoBehaviour
{
    [Header("Current Session")]
    public RemoteViewingTarget currentTarget;
    public bool sessionActive = false;
    
    [Header("UI References")]
    public UnityEngine.UI.Image npcPortraitDisplay;
    public TMPro.TextMeshProUGUI npcDescriptionText;
    public TMPro.TextMeshProUGUI instructionsText;
    public TMPro.TextMeshProUGUI coordinatesText;
    
    [Header("Session Settings")]
    public float viewingTime = 30f; // Time to study the NPC portrait
    public float sessionTimer;
    
    private List<RemoteViewingTarget> availableTargets;
    private NPCPlacement[] npcPlacements;
    
    private void Start()
    {
        LoadNPCPlacements();
    }
    
    private void LoadNPCPlacements()
    {
        // Load NPC placements from JSON file (exported from Python script)
        string filePath = System.IO.Path.Combine(Application.streamingAssetsPath, "npc_placements.json");
        
        if (System.IO.File.Exists(filePath))
        {
            string jsonContent = System.IO.File.ReadAllText(filePath);
            npcPlacements = JsonHelper.FromJson<NPCPlacement>(jsonContent);
            
            Debug.Log($"Loaded {npcPlacements.Length} NPC placements");
            PrepareRemoteViewingTargets();
        }
        else
        {
            Debug.LogError("NPC placements file not found: " + filePath);
        }
    }
    
    private void PrepareRemoteViewingTargets()
    {
        availableTargets = new List<RemoteViewingTarget>();
        
        foreach (NPCPlacement placement in npcPlacements)
        {
            RemoteViewingTarget target = new RemoteViewingTarget
            {
                placement = placement,
                npc = LoadNPCData(placement.npc_id)
            };
            
            // Load NPC portrait
            target.npc_portrait = LoadNPCPortrait(target.npc.portrait_path);
            
            if (target.npc_portrait != null)
            {
                availableTargets.Add(target);
            }
        }
        
        Debug.Log($"Prepared {availableTargets.Count} remote viewing targets");
    }
    
    private NPC LoadNPCData(string npcId)
    {
        // In a full implementation, this would load from a separate NPC database
        // For MVP, we'll create a simplified version
        return new NPC
        {
            id = npcId,
            name = "Generated NPC",
            description = "A randomly generated person for remote viewing practice"
        };
    }
    
    private Texture2D LoadNPCPortrait(string portraitPath)
    {
        // Load portrait from StreamingAssets or Resources
        string fullPath = System.IO.Path.Combine(Application.streamingAssetsPath, portraitPath);
        
        if (System.IO.File.Exists(fullPath))
        {
            byte[] fileData = System.IO.File.ReadAllBytes(fullPath);
            Texture2D texture = new Texture2D(2, 2);
            texture.LoadImage(fileData);
            return texture;
        }
        
        return null;
    }
    
    public void StartNPCRemoteViewingSession()
    {
        if (sessionActive || availableTargets.Count == 0) return;
        
        // Select random target
        currentTarget = availableTargets[Random.Range(0, availableTargets.Count)];
        sessionActive = true;
        sessionTimer = viewingTime;
        
        // Display NPC portrait and information
        DisplayNPCInformation();
        
        // Start viewing phase
        StartViewingPhase();
    }
    
    private void DisplayNPCInformation()
    {
        if (npcPortraitDisplay != null && currentTarget.npc_portrait != null)
        {
            npcPortraitDisplay.sprite = Sprite.Create(
                currentTarget.npc_portrait,
                new Rect(0, 0, currentTarget.npc_portrait.width, currentTarget.npc_portrait.height),
                new Vector2(0.5f, 0.5f)
            );
        }
        
        if (npcDescriptionText != null)
        {
            npcDescriptionText.text = currentTarget.npc.description;
        }
        
        if (instructionsText != null)
        {
            instructionsText.text = "Study this person carefully. You will need to locate where they are in the world using only your psychic abilities.";
        }
    }
    
    private void StartViewingPhase()
    {
        // Phase 1: Study the NPC (30 seconds)
        if (instructionsText != null)
        {
            instructionsText.text = $"Study this person for {viewingTime} seconds. Memorize their appearance.";
        }
        
        Invoke("StartRemoteViewingPhase", viewingTime);
    }
    
    private void StartRemoteViewingPhase()
    {
        // Phase 2: Hide portrait and begin remote viewing
        if (npcPortraitDisplay != null)
        {
            npcPortraitDisplay.gameObject.SetActive(false);
        }
        
        if (instructionsText != null)
        {
            instructionsText.text = "Now, using your psychic abilities, try to sense where this person is located in the world. Focus and let impressions come to you.";
        }
        
        // Start the standard remote viewing question phase
        StartLocationQuestions();
    }
    
    private void StartLocationQuestions()
    {
        // Create questions specific to finding the NPC
        List<Question> npcQuestions = GenerateNPCLocationQuestions();
        
        // Use existing question manager but with NPC-specific questions
        GameManager.Instance.questionManager.StartNPCQuestions(npcQuestions, currentTarget);
    }
    
    private List<Question> GenerateNPCLocationQuestions()
    {
        List<Question> questions = new List<Question>();
        
        // Question 1: Geographic region
        questions.Add(new Question
        {
            questionText = "What geographic region do you sense this person is in?",
            options = new string[] { "Europe", "Asia", "North America", "Other" },
            correctAnswerIndex = GetCorrectRegionIndex(currentTarget.placement.country),
            category = "geography"
        });
        
        // Question 2: Environment type
        questions.Add(new Question
        {
            questionText = "What type of environment is this person in?",
            options = new string[] { "Urban/City", "Natural/Outdoor", "Historical Site", "Indoor Location" },
            correctAnswerIndex = GetCorrectEnvironmentIndex(),
            category = "environment"
        });
        
        // Question 3: Climate/Weather sense
        questions.Add(new Question
        {
            questionText = "What do you sense about the climate where this person is?",
            options = new string[] { "Warm/Tropical", "Temperate", "Cold", "Arid/Desert" },
            correctAnswerIndex = GetCorrectClimateIndex(),
            category = "climate"
        });
        
        // Question 4: Time of day
        questions.Add(new Question
        {
            questionText = "What time of day do you sense it is where this person is located?",
            options = new string[] { "Morning", "Afternoon", "Evening", "Night" },
            correctAnswerIndex = Random.Range(0, 4), // Random for MVP
            category = "time"
        });
        
        // Question 5: Activity level
        questions.Add(new Question
        {
            questionText = "What do you sense about the activity level around this person?",
            options = new string[] { "Very busy/crowded", "Moderate activity", "Quiet/peaceful", "Completely isolated" },
            correctAnswerIndex = GetCorrectActivityIndex(),
            category = "activity"
        });
        
        return questions;
    }
    
    private int GetCorrectRegionIndex(string country)
    {
        // Simple mapping - in full version, use comprehensive country database
        string[] europe = { "france", "germany", "italy", "spain", "uk", "england" };
        string[] asia = { "japan", "china", "india", "thailand", "korea" };
        string[] northAmerica = { "usa", "canada", "mexico", "united states" };
        
        string countryLower = country.ToLower();
        
        foreach (string c in europe)
            if (countryLower.Contains(c)) return 0;
        
        foreach (string c in asia)
            if (countryLower.Contains(c)) return 1;
        
        foreach (string c in northAmerica)
            if (countryLower.Contains(c)) return 2;
        
        return 3; // Other
    }
    
    private int GetCorrectEnvironmentIndex()
    {
        // Determine based on target category or location
        // For MVP, use random but could be enhanced with location analysis
        return Random.Range(0, 4);
    }
    
    private int GetCorrectClimateIndex()
    {
        // Could be determined by latitude/longitude and season
        // For MVP, use random
        return Random.Range(0, 4);
    }
    
    private int GetCorrectActivityIndex()
    {
        // Could be determined by location type (urban vs rural)
        // For MVP, use random
        return Random.Range(0, 4);
    }
    
    public void OnQuestionsComplete()
    {
        // Reveal the actual location
        StartRevealPhase();
    }
    
    private void StartRevealPhase()
    {
        // Show the actual coordinates
        if (coordinatesText != null)
        {
            coordinatesText.text = $"Actual Location:\nLat: {currentTarget.placement.latitude:F4}°\nLon: {currentTarget.placement.longitude:F4}°\n{currentTarget.placement.location_name}, {currentTarget.placement.country}";
        }
        
        if (instructionsText != null)
        {
            instructionsText.text = $"The person was actually located at: {currentTarget.placement.location_name}, {currentTarget.placement.country}\n\n{currentTarget.placement.placement_description}";
        }
        
        // Trigger map reveal to show actual location
        if (GameManager.Instance.mapManager != null)
        {
            Target mapTarget = new Target
            {
                latitude = currentTarget.placement.latitude,
                longitude = currentTarget.placement.longitude,
                name = currentTarget.placement.location_name
            };
            
            GameManager.Instance.mapManager.TriggerReveal(mapTarget);
        }
    }
    
    public void EndSession()
    {
        sessionActive = false;
        currentTarget = null;
        
        // Reset UI
        if (npcPortraitDisplay != null)
        {
            npcPortraitDisplay.gameObject.SetActive(true);
            npcPortraitDisplay.sprite = null;
        }
        
        if (instructionsText != null)
        {
            instructionsText.text = "Session complete. Ready for next remote viewing challenge.";
        }
    }
    
    private void Update()
    {
        if (sessionActive && sessionTimer > 0)
        {
            sessionTimer -= Time.deltaTime;
            
            // Update timer display if needed
            if (sessionTimer <= 0)
            {
                // Timer expired, move to next phase
                sessionTimer = 0;
            }
        }
    }
}

// Helper class for JSON array deserialization
public static class JsonHelper
{
    public static T[] FromJson<T>(string json)
    {
        Wrapper<T> wrapper = JsonUtility.FromJson<Wrapper<T>>(json);
        return wrapper.Items;
    }
    
    [System.Serializable]
    private class Wrapper<T>
    {
        public T[] Items;
    }
}

