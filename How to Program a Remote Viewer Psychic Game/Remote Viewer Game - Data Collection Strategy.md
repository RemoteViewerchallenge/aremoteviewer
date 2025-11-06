# Remote Viewer Game - Data Collection Strategy

## Overview

Building a comprehensive database of targets for the remote viewer game requires a multi-faceted approach to collect high-quality, geotagged photos with accurate coordinates. This document outlines strategies for data collection, database design, and automated content generation.

## Data Sources

### 1. Wikimedia Commons (Primary Source - Public Domain)

**Advantages:**
- All content is public domain or Creative Commons licensed
- Extensive collection of geotagged photos
- High-quality metadata including GPS coordinates
- Free API access
- No licensing fees or restrictions

**API Endpoints:**
- MediaWiki API for searching geotagged images
- SPARQL endpoint for complex queries
- Category-based searches for specific types of locations

**Implementation Strategy:**
```python
# Example API call to get geotagged images near coordinates
import requests

def get_wikimedia_images_near_location(lat, lon, radius=1000, limit=50):
    """
    Get geotagged images from Wikimedia Commons near specified coordinates
    """
    api_url = "https://commons.wikimedia.org/w/api.php"
    params = {
        'action': 'query',
        'format': 'json',
        'list': 'geosearch',
        'gscoord': f"{lat}|{lon}",
        'gsradius': radius,
        'gslimit': limit,
        'gsnamespace': 6  # File namespace
    }
    
    response = requests.get(api_url, params=params)
    return response.json()
```

### 2. Flickr API (Secondary Source - Licensed Content)

**Advantages:**
- Massive collection of geotagged photos
- Rich metadata and EXIF data
- Various licensing options including Creative Commons
- Advanced search capabilities

**Licensing Considerations:**
- Filter for Creative Commons or public domain only
- Respect attribution requirements
- Monitor usage limits

### 3. Government and Scientific Databases

**Sources:**
- USGS Earth Explorer (satellite imagery)
- NASA Earth Observatory
- National Geographic datasets
- Tourism board photo collections
- University research databases

### 4. Crowdsourced Content

**Community Contributions:**
- Allow players to submit their own geotagged photos
- Implement moderation system
- Reward contributors with in-game benefits
- Create photo challenges for specific locations

## Database Schema Design

### Target Table Structure

```sql
CREATE TABLE targets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    altitude DECIMAL(8, 2),
    country VARCHAR(100),
    region VARCHAR(100),
    city VARCHAR(100),
    category VARCHAR(50), -- urban, natural, historical, etc.
    difficulty_level INTEGER DEFAULT 1, -- 1-5 scale
    photo_url VARCHAR(500),
    photo_local_path VARCHAR(255),
    description TEXT,
    source VARCHAR(100), -- wikimedia, flickr, etc.
    license VARCHAR(100),
    attribution TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    usage_count INTEGER DEFAULT 0,
    average_accuracy DECIMAL(5, 4) DEFAULT 0.0
);
```

### Questions Table Structure

```sql
CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_id INTEGER REFERENCES targets(id),
    question_text TEXT NOT NULL,
    question_type VARCHAR(50), -- color, shape, environment, emotion, etc.
    option_a VARCHAR(255),
    option_b VARCHAR(255),
    option_c VARCHAR(255),
    option_d VARCHAR(255),
    correct_answer INTEGER, -- 0-3 for A-D
    difficulty_level INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

## Automated Data Collection System

### Python Data Scraper

```python
import requests
import json
import sqlite3
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import os
import time

class TargetDataCollector:
    def __init__(self, db_path="targets.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with target schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables (schema from above)
        cursor.execute('''CREATE TABLE IF NOT EXISTS targets (...)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS questions (...)''')
        
        conn.commit()
        conn.close()
    
    def collect_wikimedia_targets(self, categories, limit_per_category=100):
        """
        Collect targets from Wikimedia Commons by category
        """
        for category in categories:
            print(f"Collecting from category: {category}")
            images = self.get_wikimedia_category_images(category, limit_per_category)
            
            for image in images:
                target_data = self.process_wikimedia_image(image)
                if target_data:
                    self.save_target_to_db(target_data)
                    time.sleep(0.1)  # Rate limiting
    
    def get_wikimedia_category_images(self, category, limit):
        """Get geotagged images from a specific Wikimedia category"""
        # Implementation for Wikimedia API calls
        pass
    
    def process_wikimedia_image(self, image_data):
        """Process individual image and extract target data"""
        # Extract GPS coordinates from EXIF
        # Download and process image
        # Generate basic target information
        pass
    
    def generate_questions_for_target(self, target_data):
        """
        Automatically generate questions based on target characteristics
        """
        questions = []
        
        # Environment type question
        if target_data['category'] in ['urban', 'natural', 'historical']:
            questions.append({
                'question_text': 'What type of environment do you sense?',
                'question_type': 'environment',
                'options': ['Urban', 'Natural', 'Historical', 'Industrial'],
                'correct_answer': self.get_environment_answer(target_data['category'])
            })
        
        # Color-based question
        dominant_colors = self.analyze_image_colors(target_data['photo_local_path'])
        if dominant_colors:
            questions.append({
                'question_text': 'What is the predominant color impression?',
                'question_type': 'color',
                'options': ['Blue/Water', 'Green/Nature', 'Brown/Earth', 'Gray/Urban'],
                'correct_answer': self.get_color_answer(dominant_colors)
            })
        
        return questions
    
    def analyze_image_colors(self, image_path):
        """Analyze image to determine dominant colors"""
        # Use PIL or OpenCV to analyze color distribution
        pass
```

## Content Quality Assurance

### Automated Validation

1. **GPS Coordinate Verification:**
   - Cross-reference with multiple mapping services
   - Validate coordinates are on land (for most targets)
   - Check for reasonable altitude values

2. **Image Quality Checks:**
   - Minimum resolution requirements
   - Brightness and contrast analysis
   - Blur detection
   - Content appropriateness filtering

3. **Metadata Validation:**
   - Verify EXIF data integrity
   - Check for consistent location naming
   - Validate licensing information

### Manual Review Process

1. **Expert Review:**
   - Geography experts validate location accuracy
   - Photography experts assess image quality
   - Game designers review question difficulty

2. **Community Moderation:**
   - Player reporting system for incorrect data
   - Crowdsourced validation of targets
   - Regular accuracy audits

## Data Collection Priorities

### Phase 1: Foundation Dataset (1,000 targets)
- Famous landmarks and monuments
- Natural wonders and national parks
- Major cities and urban centers
- Historical sites

### Phase 2: Diverse Expansion (5,000 targets)
- Rural and remote locations
- Cultural and religious sites
- Industrial and commercial areas
- Transportation hubs

### Phase 3: Specialized Content (10,000+ targets)
- Career mode specific locations
- Difficulty-graded content
- Regional and cultural diversity
- Seasonal and temporal variations

## Legal and Ethical Considerations

### Licensing Compliance
- Maintain detailed attribution records
- Regular license compliance audits
- Clear usage rights documentation
- Respect photographer credits

### Privacy Protection
- Avoid images with identifiable people
- Exclude private property without permission
- Respect cultural sensitivities
- Follow data protection regulations

### Content Guidelines
- No sensitive military or security locations
- Avoid controversial or political sites
- Maintain family-friendly content
- Respect indigenous and sacred sites

## Implementation Timeline

### Week 1-2: Infrastructure Setup
- Database design and implementation
- API integration development
- Basic scraping tools

### Week 3-4: Initial Data Collection
- Wikimedia Commons integration
- First 500 targets collected
- Question generation system

### Week 5-6: Quality Assurance
- Validation systems implementation
- Manual review process
- Data cleaning and optimization

### Week 7-8: Expansion and Testing
- Additional source integration
- Performance optimization
- Game integration testing

## Success Metrics

- **Quantity:** 1,000+ high-quality targets in database
- **Quality:** 95%+ GPS accuracy validation
- **Diversity:** Coverage across all continents and environment types
- **Performance:** <2 second target loading time
- **Legal:** 100% licensing compliance
- **Player Satisfaction:** Positive feedback on target variety and quality




## New Data Source: Russian Military Bases (KML/KMZ)

**Source:** `breakingcraft/Russian-Millitary-Index` GitHub repository (KML/KMZ files)
**Integration Method:** `kml_importer.py` script
**Details:** This dataset provides coordinates and names for over 4,400 Russian military installations, including airbases, command posts, and storage facilities. This data is crucial for the 'Psychic Spy' career mode, allowing players to remote view real-world strategic locations.
**Category:** `military_base`
**Country:** `Russia`


