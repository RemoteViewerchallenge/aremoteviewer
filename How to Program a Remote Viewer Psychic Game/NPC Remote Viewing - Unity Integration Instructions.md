# NPC Remote Viewing - Unity Integration Instructions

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
