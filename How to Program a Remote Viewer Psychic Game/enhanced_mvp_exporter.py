import json
import sqlite3
from enhanced_question_system import EnhancedQuestionGenerator, SmartGradingSystem

class EnhancedQuestionExporter:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
        self.generator = EnhancedQuestionGenerator(db_path)
        self.grader = SmartGradingSystem(db_path)
    
    def generate_questions_for_all_targets(self):
        """Generate enhanced questions for all targets in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all active targets
        cursor.execute("SELECT * FROM targets WHERE is_active = 1")
        targets = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        total_questions_generated = 0
        
        for target_row in targets:
            target_data = dict(zip(columns, target_row))
            
            # Generate questions for this target
            questions = self.generator.generate_enhanced_questions(target_data, num_questions=8)
            
            # Save questions to database
            question_ids = self.generator.save_enhanced_questions(questions, target_data['id'])
            
            total_questions_generated += len(questions)
            print(f"Generated {len(questions)} questions for {target_data['name']}")
        
        conn.close()
        print(f"\nTotal questions generated: {total_questions_generated}")
        return total_questions_generated
    
    def generate_questions_for_npc_placements(self):
        """Generate enhanced questions for all NPC placements"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all NPC placements with target data
        cursor.execute('''
            SELECT np.*, t.*, n.name as npc_name, n.description as npc_description
            FROM npc_placements np
            JOIN targets t ON np.target_id = t.id
            JOIN npcs n ON np.npc_id = n.id
        ''')
        
        placements = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        total_questions_generated = 0
        
        for placement_row in placements:
            placement_data = dict(zip(columns, placement_row))
            
            # Extract target data
            target_data = {
                'id': placement_data['target_id'],
                'name': placement_data['name'],
                'latitude': placement_data['latitude'],
                'longitude': placement_data['longitude'],
                'country': placement_data['country'],
                'category': placement_data['category']
            }
            
            # Extract NPC data
            npc_data = {
                'id': placement_data['npc_id'],
                'name': placement_data['npc_name'],
                'description': placement_data['npc_description']
            }
            
            # Generate questions for this NPC placement
            questions = self.generator.generate_enhanced_questions(target_data, npc_data, num_questions=8)
            
            # Save questions to database
            question_ids = self.generator.save_enhanced_questions(
                questions, 
                target_data['id'], 
                placement_data['id']
            )
            
            total_questions_generated += len(questions)
            print(f"Generated {len(questions)} questions for NPC {npc_data['name']} at {target_data['name']}")
        
        conn.close()
        print(f"\nTotal NPC placement questions generated: {total_questions_generated}")
        return total_questions_generated
    
    def export_enhanced_questions_for_unity(self, output_file="enhanced_questions.json"):
        """Export all enhanced questions in Unity-compatible format"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT eq.*, t.name as target_name, t.latitude, t.longitude, t.country, t.category
            FROM enhanced_questions eq
            JOIN targets t ON eq.target_id = t.id
            ORDER BY eq.target_id, eq.id
        ''')
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        questions_data = []
        for row in rows:
            question_data = dict(zip(columns, row))
            
            # Format for Unity
            unity_question = {
                'id': question_data['id'],
                'targetId': question_data['target_id'],
                'npcPlacementId': question_data['npc_placement_id'],
                'category': question_data['category'],
                'questionText': question_data['question_text'],
                'options': [
                    question_data['option_a'],
                    question_data['option_b'],
                    question_data['option_c'],
                    question_data['option_d']
                ],
                'correctAnswer': question_data['correct_answer'],
                'difficultyLevel': question_data['difficulty_level'],
                'weight': float(question_data['weight']),
                'explanation': question_data['explanation'],
                'targetInfo': {
                    'name': question_data['target_name'],
                    'latitude': float(question_data['latitude']),
                    'longitude': float(question_data['longitude']),
                    'country': question_data['country'],
                    'category': question_data['category']
                }
            }
            
            questions_data.append(unity_question)
        
        conn.close()
        
        # Export to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(questions_data, f, indent=2, ensure_ascii=False)
        
        print(f"Exported {len(questions_data)} enhanced questions to {output_file}")
        return questions_data
    
    def create_question_categories_config(self, output_file="question_categories.json"):
        """Create configuration file for question categories"""
        categories_config = {
            'shapes': {
                'description': 'Geometric and structural forms',
                'weight': 1.0,
                'isSubjective': False,
                'options': ['Angular/Sharp', 'Curved/Rounded', 'Linear/Straight', 'Irregular/Organic'],
                'questionText': 'What geometric or structural impression do you sense?'
            },
            'temperatures': {
                'description': 'Thermal impressions and climate',
                'weight': 1.0,
                'isSubjective': False,
                'options': ['Very Cold', 'Cool', 'Warm', 'Very Hot'],
                'questionText': 'What temperature or climate impression do you perceive?'
            },
            'textures': {
                'description': 'Surface and material impressions',
                'weight': 1.0,
                'isSubjective': True,
                'options': ['Smooth/Polished', 'Rough/Coarse', 'Soft/Yielding', 'Hard/Solid'],
                'questionText': 'What surface or texture impression comes to you?'
            },
            'feelings': {
                'description': 'Emotional and atmospheric impressions',
                'weight': 1.2,
                'isSubjective': True,
                'options': ['Peaceful/Calm', 'Energetic/Busy', 'Mysterious/Unknown', 'Tense/Uncomfortable'],
                'questionText': 'What emotional or atmospheric feeling do you sense?'
            },
            'colors': {
                'description': 'Dominant color impressions',
                'weight': 0.8,
                'isSubjective': True,
                'options': ['Earth Tones (Brown/Tan)', 'Cool Colors (Blue/Green)', 'Warm Colors (Red/Orange)', 'Neutral (Gray/White)'],
                'questionText': 'What color impression is strongest?'
            },
            'sounds': {
                'description': 'Auditory impressions and noise levels',
                'weight': 1.0,
                'isSubjective': True,
                'options': ['Very Quiet/Silent', 'Natural Sounds', 'Human Activity', 'Mechanical/Urban Noise'],
                'questionText': 'What auditory or sound impression do you perceive?'
            },
            'movement': {
                'description': 'Motion and activity levels',
                'weight': 1.0,
                'isSubjective': False,
                'options': ['Static/Still', 'Gentle Movement', 'Active/Busy', 'Chaotic/Turbulent'],
                'questionText': 'What sense of movement or activity do you feel?'
            },
            'scale': {
                'description': 'Size and magnitude impressions',
                'weight': 1.0,
                'isSubjective': False,
                'options': ['Intimate/Small', 'Human Scale', 'Large/Imposing', 'Vast/Overwhelming'],
                'questionText': 'What impression of size or scale do you sense?'
            },
            'materials': {
                'description': 'Substance and composition impressions',
                'weight': 1.0,
                'isSubjective': False,
                'options': ['Natural/Organic', 'Stone/Mineral', 'Metal/Manufactured', 'Water/Liquid'],
                'questionText': 'What material or substance impression do you perceive?'
            },
            'time_period': {
                'description': 'Historical or temporal impressions',
                'weight': 0.9,
                'isSubjective': True,
                'options': ['Ancient/Historical', 'Traditional/Old', 'Modern/Contemporary', 'Futuristic/New'],
                'questionText': 'What temporal or historical impression do you sense?'
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(categories_config, f, indent=2, ensure_ascii=False)
        
        print(f"Created question categories configuration: {output_file}")
        return categories_config
    
    def create_enhanced_mvp_package(self, output_dir="enhanced_mvp_package"):
        """Create complete enhanced MVP package with questions and grading"""
        import os
        import shutil
        
        os.makedirs(output_dir, exist_ok=True)
        
        print("Creating Enhanced MVP Package...")
        
        # Generate questions for all targets and NPC placements
        print("1. Generating questions for targets...")
        self.generate_questions_for_all_targets()
        
        print("2. Generating questions for NPC placements...")
        self.generate_questions_for_npc_placements()
        
        # Export questions for Unity
        print("3. Exporting questions for Unity...")
        questions_data = self.export_enhanced_questions_for_unity(
            os.path.join(output_dir, "enhanced_questions.json")
        )
        
        # Create categories configuration
        print("4. Creating question categories configuration...")
        categories_config = self.create_question_categories_config(
            os.path.join(output_dir, "question_categories.json")
        )
        
        # Copy Unity scripts
        print("5. Copying Unity scripts...")
        scripts_to_copy = [
            "EnhancedQuestionManager.cs",
            "NPCRemoteViewingManager.cs"
        ]
        
        scripts_dir = os.path.join(output_dir, "Unity_Scripts")
        os.makedirs(scripts_dir, exist_ok=True)
        
        for script in scripts_to_copy:
            if os.path.exists(script):
                shutil.copy2(script, os.path.join(scripts_dir, script))
        
        # Copy existing MVP package if it exists
        if os.path.exists("mvp_npc_package"):
            print("6. Copying existing NPC package...")
            npc_dir = os.path.join(output_dir, "npc_data")
            shutil.copytree("mvp_npc_package", npc_dir, dirs_exist_ok=True)
        
        # Create integration guide
        self.create_enhanced_integration_guide(output_dir)
        
        print(f"\nEnhanced MVP Package Created in '{output_dir}':")
        print(f"  - {len(questions_data)} enhanced questions")
        print(f"  - {len(categories_config)} question categories")
        print(f"  - Unity scripts with smart grading")
        print(f"  - Complete integration guide")
        
        return output_dir
    
    def create_enhanced_integration_guide(self, output_dir):
        """Create comprehensive integration guide for enhanced system"""
        import os
        guide_content = """# Enhanced Remote Viewer Game - Integration Guide

## Overview
This enhanced package includes a sophisticated question generation and grading system that evaluates players across multiple psychic impression categories with intelligent scoring.

## Enhanced Features

### Question Categories (10 Types):
1. **Shapes** - Geometric and structural forms
2. **Temperatures** - Thermal impressions and climate  
3. **Textures** - Surface and material impressions
4. **Feelings** - Emotional and atmospheric impressions (weighted higher)
5. **Colors** - Dominant color impressions
6. **Sounds** - Auditory impressions and noise levels
7. **Movement** - Motion and activity levels
8. **Scale** - Size and magnitude impressions
9. **Materials** - Substance and composition impressions
10. **Time Period** - Historical or temporal impressions

### Smart Grading System:
- **Weighted Scoring** - Different categories have different importance
- **Difficulty Bonuses** - Harder questions worth more points
- **Consistency Bonuses** - Rewards balanced performance across categories
- **Psychic Indicators** - Analyzes response patterns for genuine psychic ability
- **Pattern Detection** - Identifies and penalizes obvious answer patterns

### Psychic Assessment Metrics:
- **Intuitive Response Ratio** - Faster correct answers indicate intuition
- **Confidence Correlation** - High confidence on correct answers
- **Subjective Accuracy** - Performance on harder-to-guess categories
- **Pattern Avoidance** - Avoiding obvious answer sequences

## Files Included:

### Data Files:
- `enhanced_questions.json` - All generated questions with metadata
- `question_categories.json` - Category configurations and weights
- `npc_data/` - NPC placement data from previous package

### Unity Scripts:
- `EnhancedQuestionManager.cs` - Main question system with smart grading
- `NPCRemoteViewingManager.cs` - NPC-based remote viewing sessions

## Unity Integration Steps:

### 1. Copy Files to Unity:
```
Assets/
├── StreamingAssets/
│   ├── enhanced_questions.json
│   ├── question_categories.json
│   └── npc_data/ (copy entire folder)
└── Scripts/
    ├── EnhancedQuestionManager.cs
    └── NPCRemoteViewingManager.cs
```

### 2. Scene Setup:
1. Create GameObject "EnhancedQuestionManager"
2. Attach `EnhancedQuestionManager` script
3. Create UI elements:
   - Question panel with text and 4 option buttons
   - Confidence slider (1-5 scale)
   - Timer display
   - Progress indicator
   - Results panel with score breakdown

### 3. UI References (assign in Inspector):
- `questionPanel` - Main question UI panel
- `questionText` - TextMeshPro for question
- `optionButtons[]` - Array of 4 buttons for answers
- `optionTexts[]` - Array of 4 TextMeshPro for button text
- `confidenceSlider` - Slider for confidence rating
- `timerText` - TextMeshPro for countdown timer
- `resultsPanel` - Results display panel
- `totalScoreText` - TextMeshPro for final score
- `accuracyText` - TextMeshPro for accuracy percentage
- `psychicScoreText` - TextMeshPro for psychic potential score

### 4. Integration with Existing Systems:
```csharp
// Start enhanced question session
var questionManager = FindObjectOfType<EnhancedQuestionManager>();
questionManager.StartEnhancedQuestionSession(currentTarget, currentNPCPlacement);
```

## Game Flow:

### Standard Remote Viewing Session:
1. **Target Selection** - Choose location/NPC placement
2. **Impression Phase** - Player focuses on coordinates (no visual)
3. **Enhanced Questions** - 6-8 questions across different categories
4. **Smart Scoring** - Comprehensive analysis of responses
5. **Detailed Results** - Category breakdown and psychic assessment
6. **Map Reveal** - Dramatic fly-to actual location

### Question Session Details:
- **30 seconds per question** (configurable)
- **Confidence rating** for each answer (1-5 scale)
- **Response time tracking** for psychic analysis
- **Immediate feedback** showing correct answers
- **Category-specific explanations**

## Scoring System:

### Base Scores:
- **Accuracy** - Percentage of correct answers
- **Weighted Score** - Accounts for question difficulty and category importance
- **Consistency Bonus** - Rewards balanced performance (up to 10 points)
- **Difficulty Bonus** - Extra points for hard questions (2 points per difficulty level)

### Psychic Assessment:
- **0-25%** - No psychic indication
- **25-50%** - Possible sensitivity
- **50-75%** - Strong psychic potential
- **75-100%** - Exceptional psychic ability

### Category Analysis:
Each category shows:
- Individual accuracy percentage
- Number correct/total
- Weighted performance
- Strength/weakness identification

## Advanced Features:

### Player Profiling:
- Track performance over multiple sessions
- Identify category strengths and weaknesses
- Calculate overall psychic gift score
- Monitor improvement trends

### Anti-Gaming Measures:
- Pattern detection prevents obvious answer sequences
- Response time analysis identifies genuine vs. guessed answers
- Confidence correlation reveals authentic impressions
- Subjective category focus (harder to fake)

### Leaderboard Integration:
- Overall psychic scores
- Category-specific rankings
- Consistency ratings
- Improvement tracking

## Testing and Validation:

### Test Scenarios:
1. **Random Guessing** - Should score around 25% with low psychic indicators
2. **Pattern Answers** - Should be detected and penalized
3. **Genuine Attempts** - Should show varied category performance
4. **Consistent Players** - Should receive consistency bonuses

### Quality Assurance:
- Verify question generation logic
- Test scoring calculations
- Validate psychic indicators
- Check UI responsiveness

## Future Enhancements:

### Planned Features:
- **Adaptive Difficulty** - Questions adjust based on player skill
- **Machine Learning** - Pattern recognition for genuine psychic ability
- **Real-World Validation** - Integration with missing persons cases
- **Biometric Integration** - Heart rate, skin conductance monitoring
- **Group Sessions** - Multiple players targeting same location

### Data Collection:
- Anonymous performance statistics
- Category effectiveness analysis
- Question difficulty calibration
- Psychic ability distribution studies

## Support and Troubleshooting:

### Common Issues:
- **Questions not loading** - Check StreamingAssets file paths
- **Scoring errors** - Verify weight calculations in code
- **UI not responding** - Check button event assignments
- **Timer issues** - Ensure coroutines are properly managed

### Debug Features:
- Console logging for question generation
- Score calculation breakdowns
- Performance timing analysis
- Category distribution verification

This enhanced system provides a scientifically-grounded approach to testing psychic abilities while maintaining engaging gameplay. The sophisticated scoring system can identify genuine psychic potential while preventing gaming of the system.
"""
        
        with open(os.path.join(output_dir, "ENHANCED_INTEGRATION_GUIDE.md"), 'w') as f:
            f.write(guide_content)

def create_enhanced_mvp():
    """Create the complete enhanced MVP package"""
    print("Creating Enhanced Remote Viewer Game MVP...")
    
    exporter = EnhancedQuestionExporter()
    package_dir = exporter.create_enhanced_mvp_package()
    
    print(f"\n🎯 Enhanced MVP Package Complete!")
    print(f"📁 Location: {package_dir}")
    print(f"\n✨ Key Features:")
    print(f"   • 10 psychic impression categories")
    print(f"   • Smart grading with psychic assessment")
    print(f"   • Anti-gaming pattern detection")
    print(f"   • Comprehensive player profiling")
    print(f"   • Unity-ready integration")
    
    print(f"\n🚀 Next Steps:")
    print(f"   1. Copy contents to Unity StreamingAssets folder")
    print(f"   2. Add scripts to your Unity project")
    print(f"   3. Set up UI components as described in guide")
    print(f"   4. Test the enhanced question system")
    print(f"   5. Begin collecting player data for psychic analysis")
    
    return package_dir

if __name__ == "__main__":
    create_enhanced_mvp()

