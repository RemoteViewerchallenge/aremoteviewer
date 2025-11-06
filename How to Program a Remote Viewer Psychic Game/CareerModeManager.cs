using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine.UI;

[System.Serializable]
public class CareerMode
{
    public string id;
    public string name;
    public string description;
    public string iconPath;
    public int requiredLevel;
    public bool isUnlocked;
    public List<Mission> missions;
    public CareerStats stats;
}

[System.Serializable]
public class Mission
{
    public int id;
    public string title;
    public string description;
    public string difficulty;
    public string targetCategory;
    public string targetCountry;
    public int requiredAccuracy;
    public float timeLimit;
    public int experienceReward;
    public bool isCompleted;
    public MissionObjective objective;
}

[System.Serializable]
public class MissionObjective
{
    public string type; // "locate_person", "identify_facility", "assess_threat", "gather_intel"
    public string description;
    public Dictionary<string, object> parameters;
}

[System.Serializable]
public class CareerStats
{
    public int level;
    public int experience;
    public int missionsCompleted;
    public float averageAccuracy;
    public int specializations;
    public List<string> achievements;
}

public class CareerModeManager : MonoBehaviour
{
    [Header("UI References")]
    public GameObject careerMenuPanel;
    public GameObject missionBriefingPanel;
    public GameObject careerProgressPanel;
    public Transform careerModesContainer;
    public GameObject careerModeButtonPrefab;
    
    [Header("Mission UI")]
    public TextMeshProUGUI missionTitleText;
    public TextMeshProUGUI missionDescriptionText;
    public TextMeshProUGUI missionObjectiveText;
    public TextMeshProUGUI difficultyText;
    public Button startMissionButton;
    
    [Header("Progress UI")]
    public TextMeshProUGUI playerLevelText;
    public TextMeshProUGUI experienceText;
    public Slider experienceBar;
    public Transform achievementsContainer;
    public GameObject achievementPrefab;
    
    private List<CareerMode> careerModes;
    private CareerMode currentCareerMode;
    private Mission currentMission;
    private EnhancedQuestionManager questionManager;
    private NPCRemoteViewingManager npcManager;
    
    private void Start()
    {
        InitializeCareerModes();
        SetupUI();
        questionManager = FindObjectOfType<EnhancedQuestionManager>();
        npcManager = FindObjectOfType<NPCRemoteViewingManager>();
    }
    
    private void InitializeCareerModes()
    {
        careerModes = new List<CareerMode>
        {
            new CareerMode
            {
                id = "psychic_detective",
                name = "Psychic Detective",
                description = "Help solve missing persons cases and locate individuals using remote viewing abilities.",
                requiredLevel = 1,
                isUnlocked = true,
                missions = GeneratePsychicDetectiveMissions(),
                stats = new CareerStats { level = 1, experience = 0 }
            },
            new CareerMode
            {
                id = "corporate_psychic",
                name = "Corporate Psychic",
                description = "Use remote viewing to locate natural resources, assess business opportunities, and provide strategic intelligence.",
                requiredLevel = 5,
                isUnlocked = false,
                missions = GenerateCorporatePsychicMissions(),
                stats = new CareerStats { level = 1, experience = 0 }
            },
            new CareerMode
            {
                id = "psychic_spy",
                name = "Psychic Spy",
                description = "Conduct intelligence operations by remote viewing military installations and strategic locations.",
                requiredLevel = 10,
                isUnlocked = false,
                missions = GeneratePsychicSpyMissions(),
                stats = new CareerStats { level = 1, experience = 0 }
            },
            new CareerMode
            {
                id = "psychic_astronaut",
                name = "Psychic Astronaut",
                description = "Explore distant planets, space stations, and cosmic phenomena through remote viewing.",
                requiredLevel = 15,
                isUnlocked = false,
                missions = GeneratePsychicAstronautMissions(),
                stats = new CareerStats { level = 1, experience = 0 }
            }
        };
    }
    
    private List<Mission> GeneratePsychicDetectiveMissions()
    {
        return new List<Mission>
        {
            new Mission
            {
                id = 1,
                title = "Missing Person: Sarah Chen",
                description = "A 28-year-old software engineer disappeared while hiking. Use remote viewing to determine her location.",
                difficulty = "Beginner",
                targetCategory = "missing_person",
                targetCountry = "USA",
                requiredAccuracy = 60,
                timeLimit = 300f,
                experienceReward = 100,
                objective = new MissionObjective
                {
                    type = "locate_person",
                    description = "Determine the general area where Sarah Chen is located",
                    parameters = new Dictionary<string, object> { {"person_id", "sarah_chen_001"} }
                }
            },
            new Mission
            {
                id = 2,
                title = "Cold Case: The Riverside Incident",
                description = "A 15-year-old cold case involving a missing family. Remote view the last known location.",
                difficulty = "Intermediate",
                targetCategory = "cold_case",
                targetCountry = "Canada",
                requiredAccuracy = 70,
                timeLimit = 450f,
                experienceReward = 200,
                objective = new MissionObjective
                {
                    type = "gather_intel",
                    description = "Gather psychic impressions about what happened at the riverside location",
                    parameters = new Dictionary<string, object> { {"case_id", "riverside_001"} }
                }
            }
        };
    }
    
    private List<Mission> GenerateCorporatePsychicMissions()
    {
        return new List<Mission>
        {
            new Mission
            {
                id = 101,
                title = "Oil Exploration: North Sea",
                description = "A petroleum company needs to identify promising drilling locations in the North Sea.",
                difficulty = "Intermediate",
                targetCategory = "natural_resources",
                targetCountry = "Norway",
                requiredAccuracy = 75,
                timeLimit = 600f,
                experienceReward = 300,
                objective = new MissionObjective
                {
                    type = "identify_facility",
                    description = "Locate areas with high probability of oil deposits",
                    parameters = new Dictionary<string, object> { {"resource_type", "oil"} }
                }
            },
            new Mission
            {
                id = 102,
                title = "Mineral Survey: Australian Outback",
                description = "Remote view potential mining sites for rare earth minerals in remote Australian locations.",
                difficulty = "Advanced",
                targetCategory = "natural_resources",
                targetCountry = "Australia",
                requiredAccuracy = 80,
                timeLimit = 720f,
                experienceReward = 400,
                objective = new MissionObjective
                {
                    type = "assess_threat",
                    description = "Evaluate the geological composition and mineral potential",
                    parameters = new Dictionary<string, object> { {"resource_type", "rare_earth"} }
                }
            }
        };
    }
    
    private List<Mission> GeneratePsychicSpyMissions()
    {
        return new List<Mission>
        {
            new Mission
            {
                id = 201,
                title = "Intelligence Gathering: Kaliningrad",
                description = "Remote view Russian military installations in the Kaliningrad region for strategic assessment.",
                difficulty = "Expert",
                targetCategory = "military_base",
                targetCountry = "Russia",
                requiredAccuracy = 85,
                timeLimit = 900f,
                experienceReward = 500,
                objective = new MissionObjective
                {
                    type = "assess_threat",
                    description = "Determine the military capabilities and threat level of the installation",
                    parameters = new Dictionary<string, object> { {"region", "kaliningrad", "classification", "strategic"} }
                }
            },
            new Mission
            {
                id = 202,
                title = "Submarine Base Reconnaissance",
                description = "Conduct remote viewing of a suspected submarine base to assess naval capabilities.",
                difficulty = "Expert",
                targetCategory = "military_base",
                targetCountry = "Russia",
                requiredAccuracy = 90,
                timeLimit = 1200f,
                experienceReward = 600,
                objective = new MissionObjective
                {
                    type = "gather_intel",
                    description = "Identify submarine types, numbers, and operational status",
                    parameters = new Dictionary<string, object> { {"facility_type", "naval_base", "focus", "submarines"} }
                }
            }
        };
    }
    
    private List<Mission> GeneratePsychicAstronautMissions()
    {
        return new List<Mission>
        {
            new Mission
            {
                id = 301,
                title = "Mars Rover Support",
                description = "Use remote viewing to assist NASA's Mars rover mission by identifying interesting geological features.",
                difficulty = "Master",
                targetCategory = "space_exploration",
                targetCountry = "Mars",
                requiredAccuracy = 70,
                timeLimit = 1800f,
                experienceReward = 800,
                objective = new MissionObjective
                {
                    type = "identify_facility",
                    description = "Locate geological formations of scientific interest on Mars",
                    parameters = new Dictionary<string, object> { {"planet", "mars", "focus", "geology"} }
                }
            },
            new Mission
            {
                id = 302,
                title = "Exoplanet Survey: Kepler-442b",
                description = "Remote view the potentially habitable exoplanet Kepler-442b to assess its surface conditions.",
                difficulty = "Legendary",
                targetCategory = "space_exploration",
                targetCountry = "Exoplanet",
                requiredAccuracy = 60,
                timeLimit = 2400f,
                experienceReward = 1000,
                objective = new MissionObjective
                {
                    type = "gather_intel",
                    description = "Determine surface conditions, atmosphere, and potential for life",
                    parameters = new Dictionary<string, object> { {"target", "kepler_442b", "focus", "habitability"} }
                }
            }
        };
    }
    
    private void SetupUI()
    {
        // Create career mode buttons
        foreach (var careerMode in careerModes)
        {
            GameObject buttonObj = Instantiate(careerModeButtonPrefab, careerModesContainer);
            Button button = buttonObj.GetComponent<Button>();
            TextMeshProUGUI buttonText = buttonObj.GetComponentInChildren<TextMeshProUGUI>();
            
            buttonText.text = careerMode.name;
            button.interactable = careerMode.isUnlocked;
            
            // Add click listener
            button.onClick.AddListener(() => SelectCareerMode(careerMode));
            
            // Visual styling based on unlock status
            if (!careerMode.isUnlocked)
            {
                buttonText.color = Color.gray;
            }
        }
        
        // Hide panels initially
        careerMenuPanel.SetActive(true);
        missionBriefingPanel.SetActive(false);
        careerProgressPanel.SetActive(false);
    }
    
    public void SelectCareerMode(CareerMode careerMode)
    {
        if (!careerMode.isUnlocked)
        {
            // Show unlock requirements
            Debug.Log($"Career mode {careerMode.name} requires level {careerMode.requiredLevel}");
            return;
        }
        
        currentCareerMode = careerMode;
        ShowMissionSelection();
    }
    
    private void ShowMissionSelection()
    {
        careerMenuPanel.SetActive(false);
        missionBriefingPanel.SetActive(true);
        
        // Show available missions for current career mode
        var availableMissions = currentCareerMode.missions.Where(m => !m.isCompleted).ToList();
        
        if (availableMissions.Count > 0)
        {
            currentMission = availableMissions[0]; // Select first available mission
            DisplayMissionBriefing(currentMission);
        }
    }
    
    private void DisplayMissionBriefing(Mission mission)
    {
        missionTitleText.text = mission.title;
        missionDescriptionText.text = mission.description;
        missionObjectiveText.text = mission.objective.description;
        difficultyText.text = $"Difficulty: {mission.difficulty}";
        
        startMissionButton.onClick.RemoveAllListeners();
        startMissionButton.onClick.AddListener(() => StartMission(mission));
    }
    
    public void StartMission(Mission mission)
    {
        currentMission = mission;
        missionBriefingPanel.SetActive(false);
        
        // Start the appropriate mission type
        switch (currentCareerMode.id)
        {
            case "psychic_detective":
                StartPsychicDetectiveMission(mission);
                break;
            case "corporate_psychic":
                StartCorporatePsychicMission(mission);
                break;
            case "psychic_spy":
                StartPsychicSpyMission(mission);
                break;
            case "psychic_astronaut":
                StartPsychicAstronautMission(mission);
                break;
        }
    }
    
    private void StartPsychicDetectiveMission(Mission mission)
    {
        // Load NPC placement for missing person case
        var npcPlacement = LoadNPCPlacementForMission(mission);
        if (npcPlacement != null)
        {
            npcManager.StartNPCRemoteViewingSession(npcPlacement, mission);
        }
    }
    
    private void StartCorporatePsychicMission(Mission mission)
    {
        // Load target location for resource exploration
        var target = LoadTargetForMission(mission);
        if (target != null)
        {
            questionManager.StartEnhancedQuestionSession(target);
        }
    }
    
    private void StartPsychicSpyMission(Mission mission)
    {
        // Load military base target from Russian military database
        var militaryTarget = LoadMilitaryTargetForMission(mission);
        if (militaryTarget != null)
        {
            questionManager.StartEnhancedQuestionSession(militaryTarget);
        }
    }
    
    private void StartPsychicAstronautMission(Mission mission)
    {
        // Load space/planetary target
        var spaceTarget = LoadSpaceTargetForMission(mission);
        if (spaceTarget != null)
        {
            questionManager.StartEnhancedQuestionSession(spaceTarget);
        }
    }
    
    private NPCPlacement LoadNPCPlacementForMission(Mission mission)
    {
        // Load from database based on mission parameters
        // This would query the NPC placements table
        return new NPCPlacement(); // Placeholder
    }
    
    private Target LoadTargetForMission(Mission mission)
    {
        // Load target based on mission category and country
        return new Target
        {
            name = "Resource Site",
            latitude = 60.0f,
            longitude = 5.0f,
            category = mission.targetCategory,
            country = mission.targetCountry
        };
    }
    
    private Target LoadMilitaryTargetForMission(Mission mission)
    {
        // Load from the Russian military bases we imported
        // Filter by region if specified in mission parameters
        return new Target
        {
            name = "Military Installation",
            latitude = 54.7f,
            longitude = 20.5f,
            category = "military_base",
            country = "Russia"
        };
    }
    
    private Target LoadSpaceTargetForMission(Mission mission)
    {
        // Create space targets (these would be fictional coordinates)
        return new Target
        {
            name = "Mars Surface",
            latitude = -14.6f, // Mars coordinates
            longitude = 175.9f,
            category = "space_exploration",
            country = "Mars"
        };
    }
    
    public void OnMissionCompleted(float accuracy, float psychicScore)
    {
        if (currentMission == null) return;
        
        bool missionSuccess = accuracy >= currentMission.requiredAccuracy;
        
        if (missionSuccess)
        {
            currentMission.isCompleted = true;
            
            // Award experience
            currentCareerMode.stats.experience += currentMission.experienceReward;
            currentCareerMode.stats.missionsCompleted++;
            
            // Update average accuracy
            float totalAccuracy = currentCareerMode.stats.averageAccuracy * (currentCareerMode.stats.missionsCompleted - 1) + accuracy;
            currentCareerMode.stats.averageAccuracy = totalAccuracy / currentCareerMode.stats.missionsCompleted;
            
            // Check for level up
            CheckForLevelUp();
            
            // Check for achievements
            CheckForAchievements(accuracy, psychicScore);
            
            // Unlock new career modes if applicable
            CheckCareerModeUnlocks();
        }
        
        ShowMissionResults(missionSuccess, accuracy, psychicScore);
    }
    
    private void CheckForLevelUp()
    {
        int newLevel = Mathf.FloorToInt(currentCareerMode.stats.experience / 1000f) + 1;
        if (newLevel > currentCareerMode.stats.level)
        {
            currentCareerMode.stats.level = newLevel;
            // Show level up notification
            Debug.Log($"Level up! Now level {newLevel} in {currentCareerMode.name}");
        }
    }
    
    private void CheckForAchievements(float accuracy, float psychicScore)
    {
        if (currentCareerMode.stats.achievements == null)
            currentCareerMode.stats.achievements = new List<string>();
        
        // Perfect accuracy achievement
        if (accuracy >= 100f && !currentCareerMode.stats.achievements.Contains("perfect_accuracy"))
        {
            currentCareerMode.stats.achievements.Add("perfect_accuracy");
            Debug.Log("Achievement unlocked: Perfect Accuracy!");
        }
        
        // High psychic score achievement
        if (psychicScore >= 90f && !currentCareerMode.stats.achievements.Contains("psychic_master"))
        {
            currentCareerMode.stats.achievements.Add("psychic_master");
            Debug.Log("Achievement unlocked: Psychic Master!");
        }
        
        // Mission streak achievements
        if (currentCareerMode.stats.missionsCompleted >= 10 && !currentCareerMode.stats.achievements.Contains("veteran"))
        {
            currentCareerMode.stats.achievements.Add("veteran");
            Debug.Log("Achievement unlocked: Veteran!");
        }
    }
    
    private void CheckCareerModeUnlocks()
    {
        // Calculate overall player level across all career modes
        int totalLevel = careerModes.Sum(cm => cm.stats.level);
        
        foreach (var careerMode in careerModes)
        {
            if (!careerMode.isUnlocked && totalLevel >= careerMode.requiredLevel)
            {
                careerMode.isUnlocked = true;
                Debug.Log($"Career mode unlocked: {careerMode.name}!");
                // Refresh UI
                SetupUI();
            }
        }
    }
    
    private void ShowMissionResults(bool success, float accuracy, float psychicScore)
    {
        // Show mission completion screen with results
        string resultText = success ? "Mission Successful!" : "Mission Failed";
        Debug.Log($"{resultText} - Accuracy: {accuracy:F1}%, Psychic Score: {psychicScore:F1}%");
        
        // Return to career mode selection after showing results
        Invoke("ReturnToCareerSelection", 3f);
    }
    
    private void ReturnToCareerSelection()
    {
        missionBriefingPanel.SetActive(false);
        careerMenuPanel.SetActive(true);
    }
    
    public void ShowCareerProgress()
    {
        careerProgressPanel.SetActive(true);
        UpdateProgressDisplay();
    }
    
    private void UpdateProgressDisplay()
    {
        if (currentCareerMode != null)
        {
            playerLevelText.text = $"Level {currentCareerMode.stats.level}";
            experienceText.text = $"{currentCareerMode.stats.experience} XP";
            
            // Update experience bar
            int currentLevelXP = (currentCareerMode.stats.level - 1) * 1000;
            int nextLevelXP = currentCareerMode.stats.level * 1000;
            float progress = (float)(currentCareerMode.stats.experience - currentLevelXP) / (nextLevelXP - currentLevelXP);
            experienceBar.value = progress;
            
            // Display achievements
            DisplayAchievements();
        }
    }
    
    private void DisplayAchievements()
    {
        // Clear existing achievement displays
        foreach (Transform child in achievementsContainer)
        {
            Destroy(child.gameObject);
        }
        
        // Create achievement items
        if (currentCareerMode.stats.achievements != null)
        {
            foreach (string achievement in currentCareerMode.stats.achievements)
            {
                GameObject achievementObj = Instantiate(achievementPrefab, achievementsContainer);
                TextMeshProUGUI achievementText = achievementObj.GetComponentInChildren<TextMeshProUGUI>();
                achievementText.text = FormatAchievementName(achievement);
            }
        }
    }
    
    private string FormatAchievementName(string achievement)
    {
        return achievement.Replace("_", " ").ToUpper();
    }
}

// Supporting classes
[System.Serializable]
public class Target
{
    public string name;
    public float latitude;
    public float longitude;
    public string category;
    public string country;
}

[System.Serializable]
public class NPCPlacement
{
    public int id;
    public string npcName;
    public Target target;
    public string description;
}

