# Career Mode System - Integration Guide

## Overview
The Career Mode system provides four distinct career paths for players to progress through, each with unique missions, objectives, and progression mechanics.

## Career Modes

### 1. Psychic Detective (Level 1+)
**Focus:** Missing persons cases and criminal investigations
**Missions:** 8 missing person cases across different countries
**Progression:** Beginner → Intermediate difficulty
**Rewards:** 100-275 XP per mission

### 2. Corporate Psychic (Level 5+)
**Focus:** Natural resource exploration and business intelligence
**Missions:** 8 resource survey missions (oil, minerals, rare earth)
**Progression:** Intermediate → Advanced difficulty
**Rewards:** 300-650 XP per mission

### 3. Psychic Spy (Level 10+)
**Focus:** Military intelligence and strategic reconnaissance
**Missions:** 20 missions using real Russian military base data
**Progression:** Expert → Master difficulty
**Rewards:** 500-750 XP per mission
**Special:** Uses imported KML data from Russian military installations

### 4. Psychic Astronaut (Level 15+)
**Focus:** Space exploration and extraterrestrial reconnaissance
**Missions:** 8 space exploration missions (Mars, Moon, exoplanets)
**Progression:** Intermediate → Legendary difficulty
**Rewards:** 600-1300 XP per mission

## Files Included

### Data Files:
- `career_missions.json` - All mission data for all career modes
- Mission objectives, requirements, and rewards

### Unity Scripts:
- `CareerModeManager.cs` - Complete career mode system implementation

## Unity Integration Steps

### 1. Scene Setup:
Create UI elements for career mode system:
- Career selection menu with 4 career mode buttons
- Mission briefing panel with mission details
- Progress tracking panel with XP and achievements
- Mission results screen

### 2. UI Component Assignment:
Assign these UI elements in the CareerModeManager Inspector:
- `careerMenuPanel` - Main career selection screen
- `missionBriefingPanel` - Mission details and start button
- `careerProgressPanel` - Player progress and achievements
- `careerModesContainer` - Parent for career mode buttons
- `careerModeButtonPrefab` - Prefab for career mode buttons

### 3. Mission UI Elements:
- `missionTitleText` - Mission name display
- `missionDescriptionText` - Mission description
- `missionObjectiveText` - Mission objective
- `difficultyText` - Mission difficulty level
- `startMissionButton` - Button to begin mission

### 4. Progress UI Elements:
- `playerLevelText` - Current career level
- `experienceText` - Current XP amount
- `experienceBar` - XP progress slider
- `achievementsContainer` - Parent for achievement displays

### 5. Integration with Enhanced Question System:
```csharp
// The CareerModeManager automatically integrates with:
EnhancedQuestionManager questionManager;
NPCRemoteViewingManager npcManager;

// Missions start appropriate session types based on career mode
```

## Mission Flow

### Standard Mission Flow:
1. **Career Selection** - Player chooses unlocked career mode
2. **Mission Briefing** - Display mission details and objectives
3. **Mission Start** - Launch appropriate remote viewing session
4. **Question Session** - Enhanced questions based on mission type
5. **Mission Results** - Evaluate performance against mission requirements
6. **Progression** - Award XP, check for level ups and achievements

### Mission Types by Career:

#### Psychic Detective:
- **locate_person** - Find missing individuals
- **gather_intel** - Investigate cold cases
- Uses NPC placement system for person-finding missions

#### Corporate Psychic:
- **identify_facility** - Locate resource deposits
- **assess_threat** - Evaluate business opportunities
- Uses natural resource location targets

#### Psychic Spy:
- **assess_threat** - Evaluate military capabilities
- **gather_intel** - Collect strategic intelligence
- **identify_facility** - Analyze military installations
- Uses real Russian military base coordinates

#### Psychic Astronaut:
- **gather_intel** - Explore space environments
- **identify_facility** - Locate scientific features
- Uses fictional space coordinates and targets

## Progression System

### Experience and Levels:
- **1000 XP per level** across all career modes
- **Level requirements** for career mode unlocks:
  - Psychic Detective: Level 1 (always unlocked)
  - Corporate Psychic: Level 5
  - Psychic Spy: Level 10
  - Psychic Astronaut: Level 15

### Achievements:
- **Perfect Accuracy** - 100% accuracy on any mission
- **Psychic Master** - 90%+ psychic potential score
- **Veteran** - Complete 10+ missions in a career mode
- **Career Specialist** - Reach level 10 in any career mode

### Mission Requirements:
Each mission has specific accuracy requirements:
- **Beginner:** 60-70% accuracy required
- **Intermediate:** 70-80% accuracy required
- **Advanced:** 80-85% accuracy required
- **Expert:** 85-90% accuracy required
- **Master:** 90%+ accuracy required
- **Legendary:** 60%+ accuracy (difficulty in target, not requirement)

## Database Integration

### Psychic Spy Missions:
Automatically uses imported Russian military base data:
```sql
SELECT * FROM targets 
WHERE category = 'military_base' AND country = 'Russia'
ORDER BY RANDOM()
```

### Mission Target Loading:
The system automatically loads appropriate targets based on:
- Mission category (military_base, natural_resources, etc.)
- Target country
- Mission parameters

## Testing and Validation

### Test Scenarios:
1. **Career Progression** - Verify level requirements and unlocks
2. **Mission Completion** - Test accuracy requirements and rewards
3. **Achievement System** - Validate achievement triggers
4. **Data Integration** - Confirm military base data loading

### Performance Considerations:
- Mission data loaded on demand
- Target selection optimized with database queries
- UI updates only when necessary

## Future Enhancements

### Planned Features:
- **Dynamic Mission Generation** - Procedurally generated missions
- **Multiplayer Missions** - Team-based remote viewing
- **Real-World Integration** - Actual missing persons cases
- **Advanced Analytics** - Player skill assessment and recommendations

This career mode system provides structured progression while maintaining the core remote viewing gameplay, with each career offering unique challenges and real-world applications.
