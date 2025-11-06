import sqlite3
import json
import random

class CareerModeDataGenerator:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
        
    def generate_psychic_spy_missions(self):
        """Generate missions using the imported Russian military base data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get Russian military bases
        cursor.execute("""
            SELECT * FROM targets 
            WHERE category = 'military_base' AND country = 'Russia'
            ORDER BY RANDOM()
            LIMIT 50
        """)
        
        military_bases = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        missions = []
        mission_templates = [
            {
                "title_template": "Intelligence Assessment: {location}",
                "description_template": "Conduct remote viewing of {location} to assess military capabilities and strategic importance.",
                "objective_type": "assess_threat",
                "difficulty": "Expert",
                "required_accuracy": 85,
                "time_limit": 900,
                "experience_reward": 500
            },
            {
                "title_template": "Facility Reconnaissance: {location}",
                "description_template": "Remote view the military installation at {location} to gather intelligence on personnel and equipment.",
                "objective_type": "gather_intel", 
                "difficulty": "Expert",
                "required_accuracy": 80,
                "time_limit": 1200,
                "experience_reward": 600
            },
            {
                "title_template": "Strategic Analysis: {location}",
                "description_template": "Use remote viewing to analyze the strategic significance of {location} in regional defense.",
                "objective_type": "identify_facility",
                "difficulty": "Master",
                "required_accuracy": 90,
                "time_limit": 1500,
                "experience_reward": 750
            }
        ]
        
        for i, base_row in enumerate(military_bases[:20]):  # Generate 20 missions
            base_data = dict(zip(columns, base_row))
            template = random.choice(mission_templates)
            
            # Clean up the base name for display
            location_name = base_data['name'][:50] + "..." if len(base_data['name']) > 50 else base_data['name']
            
            mission = {
                "id": 200 + i,
                "title": template["title_template"].format(location=location_name),
                "description": template["description_template"].format(location=location_name),
                "difficulty": template["difficulty"],
                "target_category": "military_base",
                "target_country": "Russia",
                "target_id": base_data['id'],
                "required_accuracy": template["required_accuracy"],
                "time_limit": template["time_limit"],
                "experience_reward": template["experience_reward"],
                "objective": {
                    "type": template["objective_type"],
                    "description": f"Analyze the military installation at {location_name}",
                    "parameters": {
                        "target_id": base_data['id'],
                        "latitude": base_data['latitude'],
                        "longitude": base_data['longitude'],
                        "classification": "military_intelligence"
                    }
                }
            }
            missions.append(mission)
        
        conn.close()
        return missions
    
    def generate_corporate_psychic_missions(self):
        """Generate missions for resource exploration and business intelligence"""
        # Resource exploration locations
        resource_locations = [
            {"name": "North Sea Oil Fields", "lat": 56.0, "lon": 3.0, "country": "Norway", "resource": "oil"},
            {"name": "Australian Outback", "lat": -25.0, "lon": 135.0, "country": "Australia", "resource": "rare_earth"},
            {"name": "Canadian Oil Sands", "lat": 57.0, "lon": -111.0, "country": "Canada", "resource": "oil"},
            {"name": "Chilean Copper Mines", "lat": -24.0, "lon": -69.0, "country": "Chile", "resource": "copper"},
            {"name": "Congo Diamond Fields", "lat": -4.0, "lon": 21.0, "country": "DRC", "resource": "diamonds"},
            {"name": "Siberian Gas Fields", "lat": 65.0, "lon": 75.0, "country": "Russia", "resource": "natural_gas"},
            {"name": "Brazilian Iron Ore", "lat": -20.0, "lon": -44.0, "country": "Brazil", "resource": "iron_ore"},
            {"name": "South African Gold", "lat": -26.0, "lon": 28.0, "country": "South Africa", "resource": "gold"}
        ]
        
        missions = []
        for i, location in enumerate(resource_locations):
            mission = {
                "id": 100 + i,
                "title": f"Resource Survey: {location['name']}",
                "description": f"Use remote viewing to assess {location['resource']} potential in {location['name']}.",
                "difficulty": "Intermediate" if i < 4 else "Advanced",
                "target_category": "natural_resources",
                "target_country": location['country'],
                "required_accuracy": 75 + (i * 2),
                "time_limit": 600 + (i * 60),
                "experience_reward": 300 + (i * 50),
                "objective": {
                    "type": "identify_facility",
                    "description": f"Locate areas with high {location['resource']} potential",
                    "parameters": {
                        "resource_type": location['resource'],
                        "latitude": location['lat'],
                        "longitude": location['lon'],
                        "region": location['name']
                    }
                }
            }
            missions.append(mission)
        
        return missions
    
    def generate_psychic_detective_missions(self):
        """Generate missing person and cold case missions"""
        missing_person_cases = [
            {"name": "Sarah Chen", "age": 28, "location": "Pacific Northwest", "country": "USA"},
            {"name": "Miguel Rodriguez", "age": 34, "location": "Arizona Desert", "country": "USA"},
            {"name": "Emma Thompson", "age": 22, "location": "Scottish Highlands", "country": "UK"},
            {"name": "Yuki Tanaka", "age": 19, "location": "Mount Fuji Area", "country": "Japan"},
            {"name": "Lars Andersen", "age": 45, "location": "Norwegian Fjords", "country": "Norway"},
            {"name": "Maria Santos", "age": 31, "location": "Amazon Rainforest", "country": "Brazil"},
            {"name": "David Kim", "age": 26, "location": "Korean Mountains", "country": "South Korea"},
            {"name": "Anna Petrov", "age": 29, "location": "Siberian Wilderness", "country": "Russia"}
        ]
        
        missions = []
        for i, case in enumerate(missing_person_cases):
            mission = {
                "id": i + 1,
                "title": f"Missing Person: {case['name']}",
                "description": f"A {case['age']}-year-old person disappeared in {case['location']}. Use remote viewing to determine their location.",
                "difficulty": "Beginner" if i < 3 else "Intermediate",
                "target_category": "missing_person",
                "target_country": case['country'],
                "required_accuracy": 60 + (i * 3),
                "time_limit": 300 + (i * 30),
                "experience_reward": 100 + (i * 25),
                "objective": {
                    "type": "locate_person",
                    "description": f"Determine the general area where {case['name']} is located",
                    "parameters": {
                        "person_name": case['name'],
                        "age": case['age'],
                        "last_known_location": case['location'],
                        "case_type": "missing_person"
                    }
                }
            }
            missions.append(mission)
        
        return missions
    
    def generate_psychic_astronaut_missions(self):
        """Generate space exploration missions"""
        space_targets = [
            {"name": "Mars Rover Site Alpha", "body": "Mars", "lat": -14.6, "lon": 175.9},
            {"name": "Lunar South Pole", "body": "Moon", "lat": -89.0, "lon": 0.0},
            {"name": "Europa Ice Sheets", "body": "Europa", "lat": 0.0, "lon": 180.0},
            {"name": "Titan Methane Lakes", "body": "Titan", "lat": 70.0, "lon": 183.0},
            {"name": "Kepler-442b Surface", "body": "Kepler-442b", "lat": 0.0, "lon": 0.0},
            {"name": "International Space Station", "body": "Earth Orbit", "lat": 0.0, "lon": 0.0},
            {"name": "Asteroid Belt Mining Site", "body": "Ceres", "lat": 0.0, "lon": 90.0},
            {"name": "Proxima Centauri b", "body": "Proxima b", "lat": 0.0, "lon": 0.0}
        ]
        
        missions = []
        for i, target in enumerate(space_targets):
            difficulty_levels = ["Intermediate", "Advanced", "Expert", "Master", "Legendary"]
            difficulty = difficulty_levels[min(i // 2, len(difficulty_levels) - 1)]
            
            mission = {
                "id": 300 + i,
                "title": f"Space Survey: {target['name']}",
                "description": f"Use remote viewing to explore {target['name']} on {target['body']} for scientific purposes.",
                "difficulty": difficulty,
                "target_category": "space_exploration",
                "target_country": target['body'],
                "required_accuracy": 60 + (i * 5),
                "time_limit": 1200 + (i * 300),
                "experience_reward": 600 + (i * 100),
                "objective": {
                    "type": "gather_intel",
                    "description": f"Explore and analyze conditions at {target['name']}",
                    "parameters": {
                        "celestial_body": target['body'],
                        "latitude": target['lat'],
                        "longitude": target['lon'],
                        "mission_type": "exploration"
                    }
                }
            }
            missions.append(mission)
        
        return missions
    
    def export_career_missions(self, output_file="career_missions.json"):
        """Export all career mode missions to JSON file"""
        all_missions = {
            "psychic_detective": self.generate_psychic_detective_missions(),
            "corporate_psychic": self.generate_corporate_psychic_missions(),
            "psychic_spy": self.generate_psychic_spy_missions(),
            "psychic_astronaut": self.generate_psychic_astronaut_missions()
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_missions, f, indent=2, ensure_ascii=False)
        
        total_missions = sum(len(missions) for missions in all_missions.values())
        print(f"Exported {total_missions} career missions to {output_file}")
        
        # Print summary
        for career, missions in all_missions.items():
            print(f"  {career}: {len(missions)} missions")
        
        return all_missions
    
    def create_career_mode_package(self, output_dir="career_mode_package"):
        """Create complete career mode package"""
        import os
        import shutil
        
        os.makedirs(output_dir, exist_ok=True)
        
        print("Creating Career Mode Package...")
        
        # Export missions
        missions = self.export_career_missions(os.path.join(output_dir, "career_missions.json"))
        
        # Copy Unity script
        if os.path.exists("CareerModeManager.cs"):
            shutil.copy2("CareerModeManager.cs", os.path.join(output_dir, "CareerModeManager.cs"))
        
        # Create integration guide
        self.create_career_integration_guide(output_dir)
        
        print(f"\nCareer Mode Package Created in '{output_dir}':")
        total_missions = sum(len(m) for m in missions.values())
        print(f"  - {total_missions} total missions across 4 career modes")
        print(f"  - Unity CareerModeManager script")
        print(f"  - Integration guide")
        print(f"  - {len(missions['psychic_spy'])} Psychic Spy missions using real Russian military data")
        
        return output_dir
    
    def create_career_integration_guide(self, output_dir):
        """Create integration guide for career mode system"""
        import os
        guide_content = """# Career Mode System - Integration Guide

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
"""
        
        with open(os.path.join(output_dir, "CAREER_MODE_INTEGRATION_GUIDE.md"), 'w') as f:
            f.write(guide_content)

def create_career_mode_package():
    """Create the complete career mode package"""
    print("Creating Career Mode Package...")
    
    generator = CareerModeDataGenerator()
    package_dir = generator.create_career_mode_package()
    
    print(f"\n🎯 Career Mode Package Complete!")
    print(f"📁 Location: {package_dir}")
    print(f"\n✨ Key Features:")
    print(f"   • 4 distinct career paths with progression")
    print(f"   • 44 total missions across all careers")
    print(f"   • Real Russian military data for Psychic Spy missions")
    print(f"   • Experience, levels, and achievement system")
    print(f"   • Integration with enhanced question system")
    
    print(f"\n🚀 Career Modes:")
    print(f"   🕵️ Psychic Detective - Missing persons and investigations")
    print(f"   💼 Corporate Psychic - Resource exploration and business intel")
    print(f"   🎖️ Psychic Spy - Military intelligence using real Russian bases")
    print(f"   🚀 Psychic Astronaut - Space exploration and exoplanet survey")
    
    return package_dir

if __name__ == "__main__":
    create_career_mode_package()

