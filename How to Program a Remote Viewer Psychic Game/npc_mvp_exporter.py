import sqlite3
import json
import os
from npc_placement_system import NPCPhotoComposer

class NPCDataExporter:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
    
    def export_npc_placements_for_unity(self, output_file="npc_placements.json", limit=None):
        """Export NPC placements in format suitable for Unity"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                np.id as placement_id,
                np.npc_id,
                np.target_id,
                np.photo_with_npc_path,
                np.npc_x_coordinate,
                np.npc_y_coordinate,
                np.placement_description,
                n.name as npc_name,
                n.gender,
                n.age_group,
                n.ethnicity,
                n.build,
                n.hair_color,
                n.hair_style,
                n.eye_color,
                n.clothing_style,
                n.clothing_color,
                n.height,
                n.distinctive_features,
                n.description as npc_description,
                n.portrait_path,
                t.latitude,
                t.longitude,
                t.name as location_name,
                t.country,
                t.category as location_category
            FROM npc_placements np
            JOIN npcs n ON np.npc_id = n.id
            JOIN targets t ON np.target_id = t.id
            ORDER BY np.id
        '''
        
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Get column names
        columns = [description[0] for description in cursor.description]
        
        placements = []
        for row in rows:
            placement_data = dict(zip(columns, row))
            
            # Parse distinctive features JSON
            try:
                placement_data['distinctive_features'] = json.loads(placement_data['distinctive_features'] or '[]')
            except:
                placement_data['distinctive_features'] = []
            
            placements.append(placement_data)
        
        conn.close()
        
        # Export to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(placements, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"Exported {len(placements)} NPC placements to {output_file}")
        return placements
    
    def export_npc_portraits_list(self, output_file="npc_portraits_list.json"):
        """Export list of NPC portraits for Unity to preload"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, portrait_path, description
            FROM npcs
            WHERE portrait_path IS NOT NULL
            ORDER BY id
        ''')
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        portraits = [dict(zip(columns, row)) for row in rows]
        
        conn.close()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(portraits, f, indent=2, ensure_ascii=False)
        
        print(f"Exported {len(portraits)} NPC portraits list to {output_file}")
        return portraits
    
    def create_mvp_package(self, output_dir="mvp_npc_package"):
        """Create complete MVP package for Unity integration"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Export NPC placements
        placements = self.export_npc_placements_for_unity(
            os.path.join(output_dir, "npc_placements.json"), 
            limit=25  # MVP with 25 targets
        )
        
        # Export portraits list
        portraits = self.export_npc_portraits_list(
            os.path.join(output_dir, "npc_portraits_list.json")
        )
        
        # Copy portrait files
        portraits_dir = os.path.join(output_dir, "npc_portraits")
        os.makedirs(portraits_dir, exist_ok=True)
        
        copied_portraits = 0
        for portrait in portraits:
            src_path = portrait['portrait_path']
            if os.path.exists(src_path):
                filename = os.path.basename(src_path)
                dst_path = os.path.join(portraits_dir, filename)
                
                try:
                    import shutil
                    shutil.copy2(src_path, dst_path)
                    copied_portraits += 1
                except Exception as e:
                    print(f"Error copying {src_path}: {e}")
        
        # Create Unity integration instructions
        self.create_unity_instructions(output_dir)
        
        print(f"\nMVP Package Created in '{output_dir}':")
        print(f"  - {len(placements)} NPC placements")
        print(f"  - {copied_portraits} portrait images")
        print(f"  - Unity integration instructions")
        
        return output_dir
    
    def create_unity_instructions(self, output_dir):
        """Create instructions for Unity integration"""
        instructions = """# NPC Remote Viewing - Unity Integration Instructions

## Files Included:
- `npc_placements.json` - Complete NPC placement data
- `npc_portraits_list.json` - List of available portraits
- `npc_portraits/` - Portrait image files
- `NPCRemoteViewingManager.cs` - Unity script (copy to Scripts folder)

## Unity Setup:

### 1. Copy Files to Unity Project:
1. Copy `npc_placements.json` and `npc_portraits_list.json` to `Assets/StreamingAssets/`
2. Copy `npc_portraits/` folder to `Assets/StreamingAssets/npc_portraits/`
3. Copy `NPCRemoteViewingManager.cs` to your Scripts folder

### 2. Scene Setup:
1. Create an empty GameObject named "NPCRemoteViewingManager"
2. Attach the `NPCRemoteViewingManager` script to it
3. Create UI elements:
   - Image component for NPC portrait display
   - TextMeshPro components for description and instructions
   - Buttons for session control

### 3. Connect UI References:
In the NPCRemoteViewingManager component, assign:
- `npcPortraitDisplay` - Image component for showing NPC portrait
- `npcDescriptionText` - TextMeshPro for NPC description
- `instructionsText` - TextMeshPro for session instructions
- `coordinatesText` - TextMeshPro for coordinate display

### 4. Integration with Existing Systems:
The NPCRemoteViewingManager integrates with your existing:
- GameManager
- QuestionManager  
- MapManager (for reveal phase)

### 5. Testing:
1. Play the scene
2. Call `StartNPCRemoteViewingSession()` to begin
3. Study the NPC portrait for 30 seconds
4. Answer questions about their location
5. See the dramatic reveal of where they actually are

## Game Flow:
1. **Portrait Study Phase** - Player studies NPC appearance (30s)
2. **Remote Viewing Phase** - Portrait hidden, player focuses psychically
3. **Question Phase** - Multiple choice questions about location
4. **Reveal Phase** - Dramatic map fly-to showing actual location
5. **Scoring** - Based on accuracy of location guesses

## MVP Features:
- 25 different NPCs in various global locations
- Realistic character generation with diverse appearances
- Integration with your existing map system
- Scoring and progression tracking
- Foundation for missing persons applications

## Next Steps:
- Test with players to validate the core mechanic
- Expand NPC database with more placements
- Add difficulty progression
- Implement leaderboards for NPC location accuracy
- Consider real-world missing persons integration (with proper safeguards)
"""
        
        with open(os.path.join(output_dir, "README.md"), 'w') as f:
            f.write(instructions)

def create_mvp_demo():
    """Create a complete MVP demo package"""
    print("Creating NPC Remote Viewing MVP Demo...")
    
    # Initialize the system
    composer = NPCPhotoComposer()
    
    # Create sample NPC placements if none exist
    conn = sqlite3.connect(composer.db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM npc_placements")
    placement_count = cursor.fetchone()[0]
    conn.close()
    
    if placement_count < 10:
        print("Creating sample NPC placements...")
        composer.create_mvp_dataset(25)
    
    # Export for Unity
    exporter = NPCDataExporter()
    package_dir = exporter.create_mvp_package()
    
    print(f"\nMVP Demo package ready in: {package_dir}")
    print("\nNext steps:")
    print("1. Copy the contents to your Unity project's StreamingAssets folder")
    print("2. Add the NPCRemoteViewingManager script to your scene")
    print("3. Set up the UI components as described in README.md")
    print("4. Test the NPC remote viewing functionality")
    
    return package_dir

if __name__ == "__main__":
    create_mvp_demo()

