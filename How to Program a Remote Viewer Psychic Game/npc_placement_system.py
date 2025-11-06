import random
import json
from PIL import Image, ImageDraw, ImageFont
import os
import sqlite3
from datetime import datetime

class NPCGenerator:
    def __init__(self):
        self.ethnicities = [
            'caucasian', 'african', 'asian', 'hispanic', 'middle_eastern', 'indian'
        ]
        
        self.hair_colors = [
            'black', 'brown', 'blonde', 'red', 'gray', 'white'
        ]
        
        self.hair_styles = [
            'short', 'medium', 'long', 'curly', 'straight', 'wavy', 'bald'
        ]
        
        self.eye_colors = [
            'brown', 'blue', 'green', 'hazel', 'gray'
        ]
        
        self.clothing_styles = [
            'casual', 'business', 'formal', 'sporty', 'bohemian', 'punk', 'vintage'
        ]
        
        self.clothing_colors = [
            'black', 'white', 'blue', 'red', 'green', 'yellow', 'purple', 'orange', 'gray', 'brown'
        ]
        
        self.ages = ['young_adult', 'middle_aged', 'elderly']
        self.genders = ['male', 'female']
        self.builds = ['slim', 'average', 'heavy', 'athletic']
        
        # Names database
        self.first_names = {
            'male': ['James', 'John', 'Robert', 'Michael', 'William', 'David', 'Richard', 'Joseph', 'Thomas', 'Christopher',
                    'Daniel', 'Matthew', 'Anthony', 'Mark', 'Donald', 'Steven', 'Paul', 'Andrew', 'Joshua', 'Kenneth'],
            'female': ['Mary', 'Patricia', 'Jennifer', 'Linda', 'Elizabeth', 'Barbara', 'Susan', 'Jessica', 'Sarah', 'Karen',
                      'Nancy', 'Lisa', 'Betty', 'Helen', 'Sandra', 'Donna', 'Carol', 'Ruth', 'Sharon', 'Michelle']
        }
        
        self.last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                          'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']
    
    def generate_npc(self):
        """Generate a random NPC with detailed characteristics"""
        gender = random.choice(self.genders)
        
        npc = {
            'id': self.generate_npc_id(),
            'name': f"{random.choice(self.first_names[gender])} {random.choice(self.last_names)}",
            'gender': gender,
            'age_group': random.choice(self.ages),
            'ethnicity': random.choice(self.ethnicities),
            'build': random.choice(self.builds),
            'hair_color': random.choice(self.hair_colors),
            'hair_style': random.choice(self.hair_styles),
            'eye_color': random.choice(self.eye_colors),
            'clothing_style': random.choice(self.clothing_styles),
            'clothing_color': random.choice(self.clothing_colors),
            'height': self.generate_height(gender),
            'distinctive_features': self.generate_distinctive_features(),
            'created_at': datetime.now().isoformat()
        }
        
        return npc
    
    def generate_npc_id(self):
        """Generate unique NPC ID"""
        return f"NPC_{random.randint(100000, 999999)}"
    
    def generate_height(self, gender):
        """Generate realistic height based on gender"""
        if gender == 'male':
            return random.randint(165, 195)  # cm
        else:
            return random.randint(155, 180)  # cm
    
    def generate_distinctive_features(self):
        """Generate optional distinctive features"""
        features = []
        possible_features = [
            'glasses', 'beard', 'mustache', 'tattoo', 'scar', 'piercing', 
            'hat', 'jewelry', 'backpack', 'walking_stick'
        ]
        
        # 30% chance of having 1-2 distinctive features
        if random.random() < 0.3:
            num_features = random.randint(1, 2)
            features = random.sample(possible_features, num_features)
        
        return features
    
    def create_npc_description(self, npc):
        """Create a detailed text description of the NPC"""
        description = f"{npc['name']} is a {npc['age_group'].replace('_', ' ')} {npc['ethnicity']} {npc['gender']} "
        description += f"with {npc['hair_color']} {npc['hair_style']} hair and {npc['eye_color']} eyes. "
        description += f"They have a {npc['build']} build and are approximately {npc['height']}cm tall. "
        description += f"They are wearing {npc['clothing_style']} {npc['clothing_color']} clothing."
        
        if npc['distinctive_features']:
            description += f" Distinctive features: {', '.join(npc['distinctive_features'])}."
        
        return description
    
    def create_npc_portrait(self, npc, output_path):
        """Create a simple portrait representation of the NPC"""
        # Create a 300x400 portrait image
        img = Image.new('RGB', (300, 400), color='lightgray')
        draw = ImageDraw.Draw(img)
        
        # Try to load a font, fallback to default if not available
        try:
            font = ImageFont.truetype("arial.ttf", 16)
            title_font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
            title_font = ImageFont.load_default()
        
        # Draw basic portrait placeholder
        # Head (circle)
        head_color = self.get_skin_color(npc['ethnicity'])
        draw.ellipse([100, 50, 200, 150], fill=head_color, outline='black')
        
        # Hair
        hair_color = self.get_hair_color_rgb(npc['hair_color'])
        if npc['hair_style'] != 'bald':
            draw.ellipse([90, 40, 210, 120], fill=hair_color, outline='black')
        
        # Eyes
        eye_color = self.get_eye_color_rgb(npc['eye_color'])
        draw.ellipse([120, 80, 130, 90], fill=eye_color, outline='black')
        draw.ellipse([170, 80, 180, 90], fill=eye_color, outline='black')
        
        # Body (rectangle for clothing)
        clothing_color = self.get_clothing_color_rgb(npc['clothing_color'])
        draw.rectangle([125, 150, 175, 300], fill=clothing_color, outline='black')
        
        # Add text information
        y_offset = 320
        draw.text((10, y_offset), f"Name: {npc['name']}", fill='black', font=font)
        draw.text((10, y_offset + 20), f"Age: {npc['age_group'].replace('_', ' ')}", fill='black', font=font)
        draw.text((10, y_offset + 40), f"Build: {npc['build']}", fill='black', font=font)
        draw.text((10, y_offset + 60), f"Height: {npc['height']}cm", fill='black', font=font)
        
        # Save the portrait
        img.save(output_path)
        return output_path
    
    def get_skin_color(self, ethnicity):
        """Get approximate skin color for ethnicity"""
        colors = {
            'caucasian': '#FDBCB4',
            'african': '#8D5524',
            'asian': '#F1C27D',
            'hispanic': '#E0AC69',
            'middle_eastern': '#C68642',
            'indian': '#AE7242'
        }
        return colors.get(ethnicity, '#FDBCB4')
    
    def get_hair_color_rgb(self, hair_color):
        """Get RGB color for hair"""
        colors = {
            'black': '#000000',
            'brown': '#8B4513',
            'blonde': '#FFD700',
            'red': '#FF4500',
            'gray': '#808080',
            'white': '#FFFFFF'
        }
        return colors.get(hair_color, '#8B4513')
    
    def get_eye_color_rgb(self, eye_color):
        """Get RGB color for eyes"""
        colors = {
            'brown': '#8B4513',
            'blue': '#0000FF',
            'green': '#008000',
            'hazel': '#8E7618',
            'gray': '#808080'
        }
        return colors.get(eye_color, '#8B4513')
    
    def get_clothing_color_rgb(self, clothing_color):
        """Get RGB color for clothing"""
        colors = {
            'black': '#000000',
            'white': '#FFFFFF',
            'blue': '#0000FF',
            'red': '#FF0000',
            'green': '#008000',
            'yellow': '#FFFF00',
            'purple': '#800080',
            'orange': '#FFA500',
            'gray': '#808080',
            'brown': '#8B4513'
        }
        return colors.get(clothing_color, '#808080')

class NPCPhotoComposer:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
        self.npc_generator = NPCGenerator()
        self.init_npc_database()
    
    def init_npc_database(self):
        """Initialize NPC-related database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS npcs (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                gender TEXT,
                age_group TEXT,
                ethnicity TEXT,
                build TEXT,
                hair_color TEXT,
                hair_style TEXT,
                eye_color TEXT,
                clothing_style TEXT,
                clothing_color TEXT,
                height INTEGER,
                distinctive_features TEXT,
                description TEXT,
                portrait_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS npc_placements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                npc_id TEXT REFERENCES npcs(id),
                target_id INTEGER REFERENCES targets(id),
                photo_with_npc_path TEXT,
                npc_x_coordinate INTEGER,
                npc_y_coordinate INTEGER,
                placement_description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS remote_viewing_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                npc_placement_id INTEGER REFERENCES npc_placements(id),
                player_id TEXT,
                session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                session_end TIMESTAMP,
                player_guess_lat DECIMAL(10, 8),
                player_guess_lon DECIMAL(11, 8),
                distance_error_km DECIMAL(10, 3),
                accuracy_score DECIMAL(5, 4),
                session_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def place_npc_in_photo(self, target_id, npc_data=None):
        """Place an NPC in a target photo and record coordinates"""
        # Get target information
        target = self.get_target_by_id(target_id)
        if not target:
            return None
        
        # Generate NPC if not provided
        if not npc_data:
            npc_data = self.npc_generator.generate_npc()
        
        # Save NPC to database
        self.save_npc_to_db(npc_data)
        
        # Create NPC portrait
        os.makedirs('npc_portraits', exist_ok=True)
        portrait_path = f"npc_portraits/{npc_data['id']}_portrait.png"
        self.npc_generator.create_npc_portrait(npc_data, portrait_path)
        
        # Update NPC with portrait path
        self.update_npc_portrait_path(npc_data['id'], portrait_path)
        
        # Simulate placing NPC in photo (for MVP, we'll use coordinate simulation)
        placement_data = self.simulate_npc_placement(target, npc_data)
        
        # Save placement to database
        placement_id = self.save_npc_placement(npc_data['id'], target_id, placement_data)
        
        return {
            'npc': npc_data,
            'target': target,
            'placement': placement_data,
            'placement_id': placement_id,
            'portrait_path': portrait_path
        }
    
    def simulate_npc_placement(self, target, npc_data):
        """Simulate placing NPC in photo with realistic coordinates"""
        # For MVP, we'll simulate the placement with random but realistic coordinates
        # In a full implementation, this would use actual image composition
        
        # Simulate photo dimensions (typical camera photo)
        photo_width = 1920
        photo_height = 1080
        
        # Place NPC in a realistic location (not at edges)
        margin = 100
        npc_x = random.randint(margin, photo_width - margin)
        npc_y = random.randint(margin, photo_height - margin)
        
        # Generate placement description
        placement_description = self.generate_placement_description(npc_x, npc_y, photo_width, photo_height, target)
        
        return {
            'npc_x_coordinate': npc_x,
            'npc_y_coordinate': npc_y,
            'photo_width': photo_width,
            'photo_height': photo_height,
            'placement_description': placement_description,
            'photo_with_npc_path': f"composed_photos/{npc_data['id']}_{target['id']}_composed.jpg"
        }
    
    def generate_placement_description(self, x, y, width, height, target):
        """Generate description of where NPC is placed in the photo"""
        # Determine position in photo
        h_position = "left" if x < width/3 else "right" if x > 2*width/3 else "center"
        v_position = "top" if y < height/3 else "bottom" if y > 2*height/3 else "middle"
        
        position_desc = f"{v_position}-{h_position}" if v_position != "middle" or h_position != "center" else "center"
        
        # Add context based on target category
        context_descriptions = {
            'urban': ['standing on a street corner', 'walking past a building', 'sitting on a bench', 'near a storefront'],
            'natural': ['standing by a tree', 'on a hiking trail', 'near the water', 'on a rock formation'],
            'historical': ['near the monument', 'by the entrance', 'in the courtyard', 'on the steps'],
            'religious': ['near the entrance', 'in the courtyard', 'by the altar area', 'on the grounds']
        }
        
        category = target.get('category', 'general')
        context_options = context_descriptions.get(category, ['in the scene', 'visible in the area'])
        context = random.choice(context_options)
        
        return f"Located in the {position_desc} of the photo, {context}"
    
    def get_target_by_id(self, target_id):
        """Get target information from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM targets WHERE id = ?", (target_id,))
        row = cursor.fetchone()
        
        if row:
            columns = [description[0] for description in cursor.description]
            target = dict(zip(columns, row))
            conn.close()
            return target
        
        conn.close()
        return None
    
    def save_npc_to_db(self, npc_data):
        """Save NPC to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO npcs (
                id, name, gender, age_group, ethnicity, build, hair_color, hair_style,
                eye_color, clothing_style, clothing_color, height, distinctive_features, description
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            npc_data['id'], npc_data['name'], npc_data['gender'], npc_data['age_group'],
            npc_data['ethnicity'], npc_data['build'], npc_data['hair_color'], npc_data['hair_style'],
            npc_data['eye_color'], npc_data['clothing_style'], npc_data['clothing_color'],
            npc_data['height'], json.dumps(npc_data['distinctive_features']),
            self.npc_generator.create_npc_description(npc_data)
        ))
        
        conn.commit()
        conn.close()
    
    def update_npc_portrait_path(self, npc_id, portrait_path):
        """Update NPC portrait path in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("UPDATE npcs SET portrait_path = ? WHERE id = ?", (portrait_path, npc_id))
        
        conn.commit()
        conn.close()
    
    def save_npc_placement(self, npc_id, target_id, placement_data):
        """Save NPC placement to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO npc_placements (
                npc_id, target_id, photo_with_npc_path, npc_x_coordinate, npc_y_coordinate, placement_description
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            npc_id, target_id, placement_data['photo_with_npc_path'],
            placement_data['npc_x_coordinate'], placement_data['npc_y_coordinate'],
            placement_data['placement_description']
        ))
        
        placement_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return placement_id
    
    def get_random_npc_placement(self):
        """Get a random NPC placement for a remote viewing session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT np.*, n.*, t.latitude, t.longitude, t.name as location_name, t.country
            FROM npc_placements np
            JOIN npcs n ON np.npc_id = n.id
            JOIN targets t ON np.target_id = t.id
            ORDER BY RANDOM()
            LIMIT 1
        ''')
        
        row = cursor.fetchone()
        if row:
            columns = [description[0] for description in cursor.description]
            placement = dict(zip(columns, row))
            conn.close()
            return placement
        
        conn.close()
        return None
    
    def create_mvp_dataset(self, num_placements=50):
        """Create a dataset of NPC placements for MVP testing"""
        print(f"Creating MVP dataset with {num_placements} NPC placements...")
        
        # Get available targets
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM targets WHERE is_active = 1 LIMIT ?", (num_placements,))
        target_ids = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        if not target_ids:
            print("No targets available. Please run data collection first.")
            return
        
        placements = []
        for i, target_id in enumerate(target_ids):
            print(f"Creating placement {i+1}/{len(target_ids)}...")
            placement_result = self.place_npc_in_photo(target_id)
            if placement_result:
                placements.append(placement_result)
        
        print(f"Created {len(placements)} NPC placements for MVP testing")
        return placements

# Example usage and testing
if __name__ == "__main__":
    composer = NPCPhotoComposer()
    
    # Create MVP dataset
    placements = composer.create_mvp_dataset(20)
    
    # Test getting a random placement
    test_placement = composer.get_random_npc_placement()
    if test_placement:
        print("\nSample NPC Placement for Remote Viewing:")
        print(f"NPC: {test_placement['name']}")
        print(f"Description: {test_placement['description']}")
        print(f"Location: {test_placement['location_name']}, {test_placement['country']}")
        print(f"Coordinates: {test_placement['latitude']}, {test_placement['longitude']}")
        print(f"Placement: {test_placement['placement_description']}")
        print(f"Portrait: {test_placement['portrait_path']}")

