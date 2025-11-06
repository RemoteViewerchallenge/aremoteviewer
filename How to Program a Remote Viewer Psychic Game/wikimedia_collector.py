import requests
import json
import sqlite3
import os
import time
from datetime import datetime
from PIL import Image
import hashlib

class WikimediaTargetCollector:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
        self.base_url = "https://commons.wikimedia.org/w/api.php"
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with target schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS targets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(255) NOT NULL,
                latitude DECIMAL(10, 8) NOT NULL,
                longitude DECIMAL(11, 8) NOT NULL,
                altitude DECIMAL(8, 2),
                country VARCHAR(100),
                region VARCHAR(100),
                city VARCHAR(100),
                category VARCHAR(50),
                difficulty_level INTEGER DEFAULT 1,
                photo_url VARCHAR(500),
                photo_local_path VARCHAR(255),
                description TEXT,
                source VARCHAR(100) DEFAULT 'wikimedia',
                license VARCHAR(100),
                attribution TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                usage_count INTEGER DEFAULT 0,
                average_accuracy DECIMAL(5, 4) DEFAULT 0.0,
                file_hash VARCHAR(64) UNIQUE
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_id INTEGER REFERENCES targets(id),
                question_text TEXT NOT NULL,
                question_type VARCHAR(50),
                option_a VARCHAR(255),
                option_b VARCHAR(255),
                option_c VARCHAR(255),
                option_d VARCHAR(255),
                correct_answer INTEGER,
                difficulty_level INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"Database initialized: {self.db_path}")
    
    def search_geotagged_images(self, category=None, limit=50):
        """Search for geotagged images on Wikimedia Commons"""
        params = {
            'action': 'query',
            'format': 'json',
            'generator': 'categorymembers',
            'gcmtitle': f'Category:{category}' if category else 'Category:Images with coordinates',
            'gcmlimit': limit,
            'gcmnamespace': 6,  # File namespace
            'prop': 'coordinates|imageinfo|categories',
            'iiprop': 'url|size|metadata',
            'iiurlwidth': 800,
            'coprop': 'country|region|globe'
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if 'query' in data and 'pages' in data['query']:
                return data['query']['pages']
            return {}
        
        except requests.RequestException as e:
            print(f"Error fetching data: {e}")
            return {}
    
    def get_image_coordinates(self, page_data):
        """Extract GPS coordinates from page data"""
        if 'coordinates' not in page_data:
            return None
        
        coords = page_data['coordinates'][0]
        return {
            'latitude': coords['lat'],
            'longitude': coords['lon'],
            'country': coords.get('country', ''),
            'region': coords.get('region', '')
        }
    
    def download_image(self, image_url, filename):
        """Download image from URL"""
        try:
            response = requests.get(image_url, stream=True)
            response.raise_for_status()
            
            os.makedirs('images', exist_ok=True)
            filepath = os.path.join('images', filename)
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return filepath
        
        except requests.RequestException as e:
            print(f"Error downloading image: {e}")
            return None
    
    def generate_file_hash(self, filepath):
        """Generate MD5 hash of file to avoid duplicates"""
        hash_md5 = hashlib.md5()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except:
            return None
    
    def categorize_location(self, title, description, categories):
        """Automatically categorize location based on title and categories"""
        title_lower = title.lower()
        cat_text = ' '.join(categories).lower()
        
        if any(word in title_lower for word in ['church', 'cathedral', 'temple', 'mosque', 'synagogue']):
            return 'religious'
        elif any(word in title_lower for word in ['castle', 'palace', 'fort', 'monument']):
            return 'historical'
        elif any(word in title_lower for word in ['mountain', 'lake', 'river', 'forest', 'park']):
            return 'natural'
        elif any(word in title_lower for word in ['city', 'street', 'building', 'square']):
            return 'urban'
        elif any(word in cat_text for word in ['museum', 'gallery', 'cultural']):
            return 'cultural'
        else:
            return 'general'
    
    def process_and_save_target(self, page_data):
        """Process a single image page and save as target"""
        # Extract basic info
        title = page_data.get('title', '').replace('File:', '')
        
        # Get coordinates
        coords = self.get_image_coordinates(page_data)
        if not coords:
            return False
        
        # Get image info
        if 'imageinfo' not in page_data:
            return False
        
        image_info = page_data['imageinfo'][0]
        image_url = image_info.get('thumburl', image_info.get('url'))
        
        if not image_url:
            return False
        
        # Download image
        filename = f"{page_data['pageid']}_{title[:50].replace(' ', '_')}.jpg"
        filepath = self.download_image(image_url, filename)
        
        if not filepath:
            return False
        
        # Generate file hash to avoid duplicates
        file_hash = self.generate_file_hash(filepath)
        if not file_hash:
            return False
        
        # Get categories for classification
        categories = []
        if 'categories' in page_data:
            categories = [cat['title'].replace('Category:', '') for cat in page_data['categories']]
        
        # Categorize location
        category = self.categorize_location(title, '', categories)
        
        # Prepare target data
        target_data = {
            'name': title[:255],
            'latitude': coords['latitude'],
            'longitude': coords['longitude'],
            'country': coords.get('country', '')[:100],
            'region': coords.get('region', '')[:100],
            'category': category,
            'photo_url': image_url,
            'photo_local_path': filepath,
            'description': f"Wikimedia Commons image: {title}",
            'license': 'Creative Commons or Public Domain',
            'attribution': f"Wikimedia Commons - {title}",
            'file_hash': file_hash
        }
        
        # Save to database
        return self.save_target_to_db(target_data)
    
    def save_target_to_db(self, target_data):
        """Save target data to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO targets (
                    name, latitude, longitude, country, region, category,
                    photo_url, photo_local_path, description, license, 
                    attribution, file_hash
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                target_data['name'], target_data['latitude'], target_data['longitude'],
                target_data['country'], target_data['region'], target_data['category'],
                target_data['photo_url'], target_data['photo_local_path'], 
                target_data['description'], target_data['license'],
                target_data['attribution'], target_data['file_hash']
            ))
            
            target_id = cursor.lastrowid
            conn.commit()
            
            # Generate questions for this target
            self.generate_questions_for_target(target_id, target_data)
            
            print(f"Saved target: {target_data['name']} (ID: {target_id})")
            return True
            
        except sqlite3.IntegrityError:
            print(f"Duplicate target skipped: {target_data['name']}")
            return False
        except Exception as e:
            print(f"Error saving target: {e}")
            return False
        finally:
            conn.close()
    
    def generate_questions_for_target(self, target_id, target_data):
        """Generate questions for a target"""
        questions = []
        
        # Environment question based on category
        env_options = ['Urban', 'Natural', 'Historical', 'Religious']
        env_correct = 0  # Default to Urban
        
        if target_data['category'] == 'natural':
            env_correct = 1
        elif target_data['category'] == 'historical':
            env_correct = 2
        elif target_data['category'] == 'religious':
            env_correct = 3
        
        questions.append({
            'question_text': 'What type of environment do you sense?',
            'question_type': 'environment',
            'options': env_options,
            'correct_answer': env_correct
        })
        
        # Geographic region question
        if target_data['country']:
            region_options = ['Europe', 'Asia', 'North America', 'Other']
            region_correct = self.get_region_from_country(target_data['country'])
            
            questions.append({
                'question_text': 'What geographic region do you sense?',
                'question_type': 'geography',
                'options': region_options,
                'correct_answer': region_correct
            })
        
        # Save questions to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for q in questions:
            cursor.execute('''
                INSERT INTO questions (
                    target_id, question_text, question_type,
                    option_a, option_b, option_c, option_d, correct_answer
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                target_id, q['question_text'], q['question_type'],
                q['options'][0], q['options'][1], q['options'][2], q['options'][3],
                q['correct_answer']
            ))
        
        conn.commit()
        conn.close()
    
    def get_region_from_country(self, country):
        """Map country to region for questions"""
        europe = ['france', 'germany', 'italy', 'spain', 'uk', 'united kingdom', 'england']
        asia = ['china', 'japan', 'india', 'thailand', 'korea', 'indonesia']
        north_america = ['usa', 'united states', 'canada', 'mexico']
        
        country_lower = country.lower()
        
        if any(c in country_lower for c in europe):
            return 0  # Europe
        elif any(c in country_lower for c in asia):
            return 1  # Asia
        elif any(c in country_lower for c in north_america):
            return 2  # North America
        else:
            return 3  # Other
    
    def collect_targets_by_categories(self, categories, limit_per_category=50):
        """Collect targets from multiple categories"""
        total_collected = 0
        
        for category in categories:
            print(f"\nCollecting from category: {category}")
            pages = self.search_geotagged_images(category, limit_per_category)
            
            category_count = 0
            for page_id, page_data in pages.items():
                if self.process_and_save_target(page_data):
                    category_count += 1
                    total_collected += 1
                
                # Rate limiting
                time.sleep(0.5)
            
            print(f"Collected {category_count} targets from {category}")
        
        print(f"\nTotal targets collected: {total_collected}")
        return total_collected
    
    def get_database_stats(self):
        """Get statistics about the current database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM targets")
        total_targets = cursor.fetchone()[0]
        
        cursor.execute("SELECT category, COUNT(*) FROM targets GROUP BY category")
        category_stats = cursor.fetchall()
        
        cursor.execute("SELECT COUNT(*) FROM questions")
        total_questions = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"\nDatabase Statistics:")
        print(f"Total targets: {total_targets}")
        print(f"Total questions: {total_questions}")
        print(f"Categories:")
        for category, count in category_stats:
            print(f"  {category}: {count}")
        
        return {
            'total_targets': total_targets,
            'total_questions': total_questions,
            'categories': dict(category_stats)
        }

# Example usage
if __name__ == "__main__":
    collector = WikimediaTargetCollector()
    
    # Categories to collect from (start with these)
    categories = [
        'Churches in France',
        'Castles in Germany', 
        'Mountains in Switzerland',
        'Temples in Japan',
        'Landmarks in Italy',
        'National parks in the United States',
        'Historic sites in England',
        'Mosques in Turkey'
    ]
    
    # Collect targets
    collector.collect_targets_by_categories(categories, limit_per_category=25)
    
    # Show statistics
    collector.get_database_stats()

