import sqlite3
import json
import os
from datetime import datetime
import random

class TargetDatabaseManager:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
    
    def export_targets_for_unity(self, output_file="targets_for_unity.json", limit=None):
        """Export targets in JSON format for Unity integration"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT t.*, 
                   GROUP_CONCAT(q.id || '|' || q.question_text || '|' || q.question_type || '|' || 
                               q.option_a || '|' || q.option_b || '|' || q.option_c || '|' || q.option_d || '|' || 
                               q.correct_answer, '###') as questions
            FROM targets t
            LEFT JOIN questions q ON t.id = q.target_id
            WHERE t.is_active = 1
            GROUP BY t.id
        '''
        
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Get column names
        columns = [description[0] for description in cursor.description]
        
        targets = []
        for row in rows:
            target = dict(zip(columns, row))
            
            # Parse questions
            questions_data = []
            if target['questions']:
                question_strings = target['questions'].split('###')
                for q_str in question_strings:
                    if q_str.strip():
                        parts = q_str.split('|')
                        if len(parts) >= 8:
                            questions_data.append({
                                'id': int(parts[0]),
                                'questionText': parts[1],
                                'questionType': parts[2],
                                'options': [parts[3], parts[4], parts[5], parts[6]],
                                'correctAnswer': int(parts[7])
                            })
            
            target['questions'] = questions_data
            del target['questions']  # Remove the raw string
            targets.append(target)
        
        conn.close()
        
        # Export to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(targets, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"Exported {len(targets)} targets to {output_file}")
        return targets
    
    def get_targets_by_category(self, category, limit=10):
        """Get targets filtered by category"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM targets 
            WHERE category = ? AND is_active = 1 
            ORDER BY RANDOM() 
            LIMIT ?
        ''', (category, limit))
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        targets = [dict(zip(columns, row)) for row in rows]
        conn.close()
        
        return targets
    
    def get_targets_by_difficulty(self, difficulty_level, limit=10):
        """Get targets filtered by difficulty level"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM targets 
            WHERE difficulty_level = ? AND is_active = 1 
            ORDER BY RANDOM() 
            LIMIT ?
        ''', (difficulty_level, limit))
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        targets = [dict(zip(columns, row)) for row in rows]
        conn.close()
        
        return targets
    
    def update_target_stats(self, target_id, accuracy, usage_increment=1):
        """Update target statistics after a game session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get current stats
        cursor.execute('''
            SELECT usage_count, average_accuracy FROM targets WHERE id = ?
        ''', (target_id,))
        
        result = cursor.fetchone()
        if not result:
            conn.close()
            return False
        
        current_usage, current_avg = result
        new_usage = current_usage + usage_increment
        
        # Calculate new average accuracy
        if current_usage == 0:
            new_avg = accuracy
        else:
            new_avg = ((current_avg * current_usage) + accuracy) / new_usage
        
        # Update database
        cursor.execute('''
            UPDATE targets 
            SET usage_count = ?, average_accuracy = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (new_usage, new_avg, target_id))
        
        conn.commit()
        conn.close()
        
        return True
    
    def get_database_quality_report(self):
        """Generate a quality report of the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Basic stats
        cursor.execute("SELECT COUNT(*) FROM targets WHERE is_active = 1")
        total_targets = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM questions")
        total_questions = cursor.fetchone()[0]
        
        # Category distribution
        cursor.execute('''
            SELECT category, COUNT(*) as count 
            FROM targets 
            WHERE is_active = 1 
            GROUP BY category 
            ORDER BY count DESC
        ''')
        category_stats = cursor.fetchall()
        
        # Geographic distribution
        cursor.execute('''
            SELECT country, COUNT(*) as count 
            FROM targets 
            WHERE is_active = 1 AND country != '' 
            GROUP BY country 
            ORDER BY count DESC 
            LIMIT 10
        ''')
        country_stats = cursor.fetchall()
        
        # Targets without questions
        cursor.execute('''
            SELECT COUNT(*) FROM targets t
            LEFT JOIN questions q ON t.id = q.target_id
            WHERE t.is_active = 1 AND q.id IS NULL
        ''')
        targets_without_questions = cursor.fetchone()[0]
        
        # Usage statistics
        cursor.execute('''
            SELECT 
                AVG(usage_count) as avg_usage,
                MAX(usage_count) as max_usage,
                AVG(average_accuracy) as avg_accuracy
            FROM targets 
            WHERE is_active = 1
        ''')
        usage_stats = cursor.fetchone()
        
        conn.close()
        
        report = {
            'total_targets': total_targets,
            'total_questions': total_questions,
            'targets_without_questions': targets_without_questions,
            'category_distribution': dict(category_stats),
            'top_countries': dict(country_stats),
            'usage_statistics': {
                'average_usage': round(usage_stats[0] or 0, 2),
                'max_usage': usage_stats[1] or 0,
                'average_accuracy': round(usage_stats[2] or 0, 4)
            }
        }
        
        return report
    
    def print_quality_report(self):
        """Print a formatted quality report"""
        report = self.get_database_quality_report()
        
        print("=" * 50)
        print("TARGET DATABASE QUALITY REPORT")
        print("=" * 50)
        
        print(f"Total Active Targets: {report['total_targets']}")
        print(f"Total Questions: {report['total_questions']}")
        print(f"Targets Missing Questions: {report['targets_without_questions']}")
        
        print("\nCategory Distribution:")
        for category, count in report['category_distribution'].items():
            percentage = (count / report['total_targets']) * 100
            print(f"  {category}: {count} ({percentage:.1f}%)")
        
        print("\nTop Countries:")
        for country, count in report['top_countries'].items():
            print(f"  {country}: {count}")
        
        print("\nUsage Statistics:")
        stats = report['usage_statistics']
        print(f"  Average Usage per Target: {stats['average_usage']}")
        print(f"  Most Used Target: {stats['max_usage']} times")
        print(f"  Average Player Accuracy: {stats['average_accuracy']:.1%}")
        
        # Quality recommendations
        print("\nQuality Recommendations:")
        if report['targets_without_questions'] > 0:
            print(f"  - Generate questions for {report['targets_without_questions']} targets")
        
        if report['total_targets'] < 1000:
            print(f"  - Collect more targets (current: {report['total_targets']}, goal: 1000+)")
        
        categories = report['category_distribution']
        if len(categories) < 5:
            print(f"  - Diversify categories (current: {len(categories)}, goal: 8+)")
        
        print("=" * 50)
    
    def create_career_mode_datasets(self):
        """Create specialized datasets for each career mode"""
        career_datasets = {
            'psychic_detective': {
                'categories': ['urban', 'historical', 'cultural'],
                'description': 'Urban locations, crime scenes, historical sites'
            },
            'corporate_psychic': {
                'categories': ['natural', 'industrial', 'general'],
                'description': 'Natural resources, industrial sites, business locations'
            },
            'cia_operative': {
                'categories': ['urban', 'industrial', 'general'],
                'description': 'Strategic locations, government buildings, infrastructure'
            },
            'psychic_astronaut': {
                'categories': ['natural', 'general'],
                'description': 'Remote natural locations, unusual landscapes'
            }
        }
        
        for career_mode, config in career_datasets.items():
            targets = []
            for category in config['categories']:
                category_targets = self.get_targets_by_category(category, limit=50)
                targets.extend(category_targets)
            
            # Export career-specific dataset
            filename = f"{career_mode}_targets.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    'career_mode': career_mode,
                    'description': config['description'],
                    'targets': targets
                }, f, indent=2, ensure_ascii=False, default=str)
            
            print(f"Created {career_mode} dataset: {len(targets)} targets -> {filename}")
    
    def validate_target_data(self):
        """Validate target data for common issues"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        issues = []
        
        # Check for invalid coordinates
        cursor.execute('''
            SELECT id, name, latitude, longitude FROM targets 
            WHERE latitude < -90 OR latitude > 90 OR longitude < -180 OR longitude > 180
        ''')
        invalid_coords = cursor.fetchall()
        if invalid_coords:
            issues.append(f"Invalid coordinates found in {len(invalid_coords)} targets")
        
        # Check for missing photos
        cursor.execute('''
            SELECT id, name FROM targets 
            WHERE (photo_url IS NULL OR photo_url = '') AND (photo_local_path IS NULL OR photo_local_path = '')
        ''')
        missing_photos = cursor.fetchall()
        if missing_photos:
            issues.append(f"Missing photos in {len(missing_photos)} targets")
        
        # Check for broken local file paths
        cursor.execute('''
            SELECT id, name, photo_local_path FROM targets 
            WHERE photo_local_path IS NOT NULL AND photo_local_path != ''
        ''')
        local_files = cursor.fetchall()
        broken_files = []
        for target_id, name, filepath in local_files:
            if not os.path.exists(filepath):
                broken_files.append((target_id, name, filepath))
        
        if broken_files:
            issues.append(f"Broken file paths in {len(broken_files)} targets")
        
        conn.close()
        
        if issues:
            print("Data Validation Issues Found:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("Data validation passed - no issues found!")
        
        return len(issues) == 0

# Example usage
if __name__ == "__main__":
    manager = TargetDatabaseManager()
    
    # Print quality report
    manager.print_quality_report()
    
    # Validate data
    print("\nValidating data...")
    manager.validate_target_data()
    
    # Export for Unity
    print("\nExporting targets for Unity...")
    manager.export_targets_for_unity("unity_targets.json", limit=100)
    
    # Create career mode datasets
    print("\nCreating career mode datasets...")
    manager.create_career_mode_datasets()

