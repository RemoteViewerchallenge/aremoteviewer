import requests
import json
import sqlite3
import os
import time
from datetime import datetime

class FlickrTargetCollector:
    def __init__(self, api_key, db_path="remote_viewer_targets.db"):
        self.api_key = api_key
        self.db_path = db_path
        self.base_url = "https://api.flickr.com/services/rest/"
    
    def search_geotagged_photos(self, tags=None, bbox=None, license_filter=True, per_page=100):
        """
        Search for geotagged photos on Flickr
        
        Args:
            tags: Comma-separated tags to search for
            bbox: Bounding box coordinates (min_lon,min_lat,max_lon,max_lat)
            license_filter: Only include Creative Commons licensed photos
            per_page: Number of results per page
        """
        params = {
            'method': 'flickr.photos.search',
            'api_key': self.api_key,
            'format': 'json',
            'nojsoncallback': 1,
            'has_geo': 1,  # Only geotagged photos
            'per_page': per_page,
            'extras': 'geo,license,url_m,url_l,description,tags,date_taken'
        }
        
        if tags:
            params['tags'] = tags
        
        if bbox:
            params['bbox'] = bbox
        
        if license_filter:
            # Creative Commons licenses: 1,2,3,4,5,6,9,10
            params['license'] = '1,2,3,4,5,6,9,10'
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['stat'] == 'ok':
                return data['photos']['photo']
            else:
                print(f"Flickr API error: {data.get('message', 'Unknown error')}")
                return []
        
        except requests.RequestException as e:
            print(f"Error fetching Flickr data: {e}")
            return []
    
    def get_photo_info(self, photo_id):
        """Get detailed information about a specific photo"""
        params = {
            'method': 'flickr.photos.getInfo',
            'api_key': self.api_key,
            'photo_id': photo_id,
            'format': 'json',
            'nojsoncallback': 1
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['stat'] == 'ok':
                return data['photo']
            return None
        
        except requests.RequestException as e:
            print(f"Error fetching photo info: {e}")
            return None
    
    def process_flickr_photo(self, photo_data):
        """Process a Flickr photo and convert to target format"""
        # Skip if no coordinates
        if not photo_data.get('latitude') or not photo_data.get('longitude'):
            return None
        
        # Get additional photo info
        photo_info = self.get_photo_info(photo_data['id'])
        if not photo_info:
            return None
        
        # Determine best image URL
        image_url = photo_data.get('url_l') or photo_data.get('url_m')
        if not image_url:
            return None
        
        # Extract location info
        location_info = self.get_location_info(photo_data['latitude'], photo_data['longitude'])
        
        # Categorize based on tags and title
        category = self.categorize_flickr_photo(photo_data, photo_info)
        
        target_data = {
            'name': photo_info.get('title', {}).get('_content', f"Flickr Photo {photo_data['id']}")[:255],
            'latitude': float(photo_data['latitude']),
            'longitude': float(photo_data['longitude']),
            'country': location_info.get('country', ''),
            'region': location_info.get('region', ''),
            'category': category,
            'photo_url': image_url,
            'description': photo_info.get('description', {}).get('_content', '')[:500],
            'source': 'flickr',
            'license': self.get_license_name(photo_data.get('license')),
            'attribution': f"Flickr - {photo_info.get('owner', {}).get('username', 'Unknown')}",
            'flickr_id': photo_data['id']
        }
        
        return target_data
    
    def get_location_info(self, lat, lon):
        """Get location information from coordinates using reverse geocoding"""
        # You could use a service like Nominatim (OpenStreetMap) for this
        # For now, return empty info
        return {'country': '', 'region': ''}
    
    def categorize_flickr_photo(self, photo_data, photo_info):
        """Categorize photo based on tags and title"""
        tags = photo_data.get('tags', '').lower()
        title = photo_info.get('title', {}).get('_content', '').lower()
        description = photo_info.get('description', {}).get('_content', '').lower()
        
        text = f"{tags} {title} {description}"
        
        if any(word in text for word in ['church', 'cathedral', 'temple', 'mosque', 'religious']):
            return 'religious'
        elif any(word in text for word in ['castle', 'palace', 'historic', 'monument', 'ancient']):
            return 'historical'
        elif any(word in text for word in ['mountain', 'lake', 'forest', 'nature', 'landscape', 'park']):
            return 'natural'
        elif any(word in text for word in ['city', 'urban', 'building', 'street', 'architecture']):
            return 'urban'
        elif any(word in text for word in ['museum', 'gallery', 'art', 'cultural']):
            return 'cultural'
        else:
            return 'general'
    
    def get_license_name(self, license_id):
        """Convert Flickr license ID to readable name"""
        licenses = {
            '1': 'CC BY-NC-SA 2.0',
            '2': 'CC BY-NC 2.0',
            '3': 'CC BY-NC-ND 2.0',
            '4': 'CC BY 2.0',
            '5': 'CC BY-SA 2.0',
            '6': 'CC BY-ND 2.0',
            '9': 'CC0 1.0',
            '10': 'PDM 1.0'
        }
        return licenses.get(str(license_id), 'Unknown License')
    
    def collect_by_location_tags(self, location_tags, photos_per_tag=50):
        """Collect photos by searching for location-based tags"""
        total_collected = 0
        
        for tag in location_tags:
            print(f"\nSearching for tag: {tag}")
            photos = self.search_geotagged_photos(tags=tag, per_page=photos_per_tag)
            
            tag_count = 0
            for photo in photos:
                target_data = self.process_flickr_photo(photo)
                if target_data:
                    if self.save_target_to_db(target_data):
                        tag_count += 1
                        total_collected += 1
                
                # Rate limiting (Flickr allows 3600 requests per hour)
                time.sleep(1)
            
            print(f"Collected {tag_count} targets for tag: {tag}")
        
        print(f"\nTotal Flickr targets collected: {total_collected}")
        return total_collected
    
    def save_target_to_db(self, target_data):
        """Save target to database (reuse from WikimediaTargetCollector)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO targets (
                    name, latitude, longitude, country, region, category,
                    photo_url, description, source, license, attribution
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                target_data['name'], target_data['latitude'], target_data['longitude'],
                target_data['country'], target_data['region'], target_data['category'],
                target_data['photo_url'], target_data['description'], 
                target_data['source'], target_data['license'], target_data['attribution']
            ))
            
            target_id = cursor.lastrowid
            conn.commit()
            
            print(f"Saved Flickr target: {target_data['name']} (ID: {target_id})")
            return True
            
        except sqlite3.IntegrityError:
            print(f"Duplicate target skipped: {target_data['name']}")
            return False
        except Exception as e:
            print(f"Error saving target: {e}")
            return False
        finally:
            conn.close()

# Example usage
if __name__ == "__main__":
    # You need to get a Flickr API key from https://www.flickr.com/services/api/
    FLICKR_API_KEY = "YOUR_FLICKR_API_KEY_HERE"
    
    if FLICKR_API_KEY == "YOUR_FLICKR_API_KEY_HERE":
        print("Please set your Flickr API key in the script")
        exit(1)
    
    collector = FlickrTargetCollector(FLICKR_API_KEY)
    
    # Location-based tags to search for
    location_tags = [
        'paris france',
        'tokyo japan', 
        'new york city',
        'london england',
        'rome italy',
        'sydney australia',
        'mountain landscape',
        'castle europe',
        'temple asia',
        'beach tropical'
    ]
    
    # Collect targets
    collector.collect_by_location_tags(location_tags, photos_per_tag=30)

