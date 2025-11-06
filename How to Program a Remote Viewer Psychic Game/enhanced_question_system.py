import json
import random
import sqlite3
from datetime import datetime
import math

class EnhancedQuestionGenerator:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
        self.init_enhanced_database()
        
        # Question categories based on remote viewing impressions
        self.question_categories = {
            'shapes': {
                'description': 'Geometric and structural forms',
                'weight': 1.0,
                'options': ['Angular/Sharp', 'Curved/Rounded', 'Linear/Straight', 'Irregular/Organic']
            },
            'temperatures': {
                'description': 'Thermal impressions and climate',
                'weight': 1.0,
                'options': ['Very Cold', 'Cool', 'Warm', 'Very Hot']
            },
            'textures': {
                'description': 'Surface and material impressions',
                'weight': 1.0,
                'options': ['Smooth/Polished', 'Rough/Coarse', 'Soft/Yielding', 'Hard/Solid']
            },
            'feelings': {
                'description': 'Emotional and atmospheric impressions',
                'weight': 1.2,  # Higher weight for subjective impressions
                'options': ['Peaceful/Calm', 'Energetic/Busy', 'Mysterious/Unknown', 'Tense/Uncomfortable']
            },
            'colors': {
                'description': 'Dominant color impressions',
                'weight': 0.8,  # Lower weight as colors can be subjective
                'options': ['Earth Tones (Brown/Tan)', 'Cool Colors (Blue/Green)', 'Warm Colors (Red/Orange)', 'Neutral (Gray/White)']
            },
            'sounds': {
                'description': 'Auditory impressions and noise levels',
                'weight': 1.0,
                'options': ['Very Quiet/Silent', 'Natural Sounds', 'Human Activity', 'Mechanical/Urban Noise']
            },
            'movement': {
                'description': 'Motion and activity levels',
                'weight': 1.0,
                'options': ['Static/Still', 'Gentle Movement', 'Active/Busy', 'Chaotic/Turbulent']
            },
            'scale': {
                'description': 'Size and magnitude impressions',
                'weight': 1.0,
                'options': ['Intimate/Small', 'Human Scale', 'Large/Imposing', 'Vast/Overwhelming']
            },
            'materials': {
                'description': 'Substance and composition impressions',
                'weight': 1.0,
                'options': ['Natural/Organic', 'Stone/Mineral', 'Metal/Manufactured', 'Water/Liquid']
            },
            'time_period': {
                'description': 'Historical or temporal impressions',
                'weight': 0.9,
                'options': ['Ancient/Historical', 'Traditional/Old', 'Modern/Contemporary', 'Futuristic/New']
            }
        }
    
    def init_enhanced_database(self):
        """Initialize enhanced database schema for advanced questions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Enhanced questions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enhanced_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_id INTEGER REFERENCES targets(id),
                npc_placement_id INTEGER REFERENCES npc_placements(id),
                category VARCHAR(50) NOT NULL,
                question_text TEXT NOT NULL,
                option_a VARCHAR(255),
                option_b VARCHAR(255),
                option_c VARCHAR(255),
                option_d VARCHAR(255),
                correct_answer INTEGER,
                difficulty_level INTEGER DEFAULT 1,
                weight DECIMAL(3,2) DEFAULT 1.0,
                explanation TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Enhanced session results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enhanced_session_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id VARCHAR(100),
                player_id VARCHAR(100),
                target_id INTEGER,
                npc_placement_id INTEGER,
                question_id INTEGER REFERENCES enhanced_questions(id),
                player_answer INTEGER,
                correct_answer INTEGER,
                is_correct BOOLEAN,
                partial_credit DECIMAL(3,2) DEFAULT 0.0,
                response_time_seconds DECIMAL(6,2),
                confidence_level INTEGER,
                category VARCHAR(50),
                weight DECIMAL(3,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Player psychic profile table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS player_psychic_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id VARCHAR(100) UNIQUE,
                total_sessions INTEGER DEFAULT 0,
                overall_accuracy DECIMAL(5,4) DEFAULT 0.0,
                weighted_score DECIMAL(8,4) DEFAULT 0.0,
                category_strengths TEXT, -- JSON of category accuracies
                category_weaknesses TEXT, -- JSON of category accuracies
                psychic_gift_score DECIMAL(5,4) DEFAULT 0.0,
                consistency_score DECIMAL(5,4) DEFAULT 0.0,
                improvement_trend DECIMAL(5,4) DEFAULT 0.0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def analyze_target_for_questions(self, target_data, npc_data=None):
        """Analyze target and NPC to determine appropriate question answers"""
        analysis = {}
        
        # Analyze based on location category
        category = target_data.get('category', 'general')
        latitude = float(target_data.get('latitude', 0))
        longitude = float(target_data.get('longitude', 0))
        country = target_data.get('country', '').lower()
        location_name = target_data.get('name', '').lower()
        
        # Shapes analysis
        if category == 'historical':
            analysis['shapes'] = 0  # Angular/Sharp (castles, monuments)
        elif category == 'natural':
            analysis['shapes'] = 3 if 'mountain' in location_name or 'rock' in location_name else 1  # Irregular or Curved
        elif category == 'urban':
            analysis['shapes'] = 0  # Angular/Sharp (buildings)
        else:
            analysis['shapes'] = 2  # Linear/Straight (default)
        
        # Temperature analysis based on latitude and known climate
        if abs(latitude) > 60:  # Arctic/Antarctic regions
            analysis['temperatures'] = 0  # Very Cold
        elif abs(latitude) > 40:  # Temperate regions
            analysis['temperatures'] = 1  # Cool
        elif abs(latitude) < 23.5:  # Tropical regions
            analysis['temperatures'] = 3  # Very Hot
        else:
            analysis['temperatures'] = 2  # Warm
        
        # Adjust for known cold/hot locations
        if any(word in location_name for word in ['ice', 'snow', 'glacier', 'arctic']):
            analysis['temperatures'] = 0
        elif any(word in location_name for word in ['desert', 'sahara', 'hot']):
            analysis['temperatures'] = 3
        
        # Textures analysis
        if category == 'natural':
            if any(word in location_name for word in ['beach', 'sand', 'water']):
                analysis['textures'] = 2  # Soft/Yielding
            elif any(word in location_name for word in ['mountain', 'rock', 'stone']):
                analysis['textures'] = 1  # Rough/Coarse
            else:
                analysis['textures'] = 2  # Soft/Yielding (nature default)
        elif category == 'urban':
            analysis['textures'] = 0  # Smooth/Polished (modern buildings)
        elif category == 'historical':
            analysis['textures'] = 1  # Rough/Coarse (old stone)
        else:
            analysis['textures'] = 3  # Hard/Solid (default)
        
        # Feelings analysis
        if category == 'natural':
            analysis['feelings'] = 0  # Peaceful/Calm
        elif category == 'urban':
            analysis['feelings'] = 1  # Energetic/Busy
        elif category == 'historical':
            analysis['feelings'] = 2  # Mysterious/Unknown
        elif category == 'religious':
            analysis['feelings'] = 0  # Peaceful/Calm
        else:
            analysis['feelings'] = 1  # Energetic/Busy (default)
        
        # Colors analysis
        if category == 'natural':
            if any(word in location_name for word in ['water', 'ocean', 'sea', 'lake']):
                analysis['colors'] = 1  # Cool Colors (Blue/Green)
            elif any(word in location_name for word in ['desert', 'sand', 'mountain']):
                analysis['colors'] = 0  # Earth Tones
            else:
                analysis['colors'] = 1  # Cool Colors (Green nature)
        elif category == 'urban':
            analysis['colors'] = 3  # Neutral (Gray/White)
        elif category == 'historical':
            analysis['colors'] = 0  # Earth Tones (stone, brick)
        else:
            analysis['colors'] = 3  # Neutral (default)
        
        # Sounds analysis
        if category == 'natural':
            if any(word in location_name for word in ['park', 'forest', 'mountain']):
                analysis['sounds'] = 0  # Very Quiet/Silent
            else:
                analysis['sounds'] = 1  # Natural Sounds
        elif category == 'urban':
            analysis['sounds'] = 3  # Mechanical/Urban Noise
        elif category == 'historical':
            analysis['sounds'] = 2  # Human Activity (tourists)
        else:
            analysis['sounds'] = 1  # Natural Sounds (default)
        
        # Movement analysis
        if category == 'urban':
            analysis['movement'] = 2  # Active/Busy
        elif category == 'natural':
            if any(word in location_name for word in ['water', 'river', 'ocean']):
                analysis['movement'] = 1  # Gentle Movement
            else:
                analysis['movement'] = 0  # Static/Still
        else:
            analysis['movement'] = 1  # Gentle Movement (default)
        
        # Scale analysis
        if any(word in location_name for word in ['mountain', 'canyon', 'ocean', 'desert']):
            analysis['scale'] = 3  # Vast/Overwhelming
        elif any(word in location_name for word in ['tower', 'building', 'monument']):
            analysis['scale'] = 2  # Large/Imposing
        elif category == 'urban':
            analysis['scale'] = 1  # Human Scale
        else:
            analysis['scale'] = 1  # Human Scale (default)
        
        # Materials analysis
        if category == 'natural':
            if any(word in location_name for word in ['water', 'ocean', 'sea', 'lake', 'river']):
                analysis['materials'] = 3  # Water/Liquid
            else:
                analysis['materials'] = 0  # Natural/Organic
        elif category == 'historical':
            analysis['materials'] = 1  # Stone/Mineral
        elif category == 'urban':
            analysis['materials'] = 2  # Metal/Manufactured
        else:
            analysis['materials'] = 0  # Natural/Organic (default)
        
        # Time period analysis
        if category == 'historical':
            analysis['time_period'] = 0  # Ancient/Historical
        elif category == 'urban':
            analysis['time_period'] = 2  # Modern/Contemporary
        elif category == 'natural':
            analysis['time_period'] = 0  # Ancient/Historical (timeless)
        else:
            analysis['time_period'] = 1  # Traditional/Old (default)
        
        return analysis
    
    def generate_enhanced_questions(self, target_data, npc_data=None, num_questions=6):
        """Generate enhanced questions for a target/NPC combination"""
        analysis = self.analyze_target_for_questions(target_data, npc_data)
        
        # Select diverse question categories
        selected_categories = random.sample(list(self.question_categories.keys()), 
                                          min(num_questions, len(self.question_categories)))
        
        questions = []
        for category in selected_categories:
            question_data = self.create_question_for_category(category, analysis, target_data)
            if question_data:
                questions.append(question_data)
        
        return questions
    
    def create_question_for_category(self, category, analysis, target_data):
        """Create a specific question for a category"""
        category_info = self.question_categories[category]
        
        # Generate question text
        question_texts = {
            'shapes': "What geometric or structural impression do you sense?",
            'temperatures': "What temperature or climate impression do you perceive?",
            'textures': "What surface or texture impression comes to you?",
            'feelings': "What emotional or atmospheric feeling do you sense?",
            'colors': "What color impression is strongest?",
            'sounds': "What auditory or sound impression do you perceive?",
            'movement': "What sense of movement or activity do you feel?",
            'scale': "What impression of size or scale do you sense?",
            'materials': "What material or substance impression do you perceive?",
            'time_period': "What temporal or historical impression do you sense?"
        }
        
        question = {
            'category': category,
            'question_text': question_texts[category],
            'options': category_info['options'],
            'correct_answer': analysis.get(category, 0),
            'weight': category_info['weight'],
            'difficulty_level': self.calculate_question_difficulty(category, target_data),
            'explanation': self.generate_explanation(category, analysis.get(category, 0), target_data)
        }
        
        return question
    
    def calculate_question_difficulty(self, category, target_data):
        """Calculate difficulty level for a question"""
        base_difficulty = 1
        
        # Increase difficulty for subjective categories
        if category in ['feelings', 'sounds', 'time_period']:
            base_difficulty += 1
        
        # Increase difficulty for ambiguous locations
        if target_data.get('category') == 'general':
            base_difficulty += 1
        
        # Decrease difficulty for very distinctive locations
        location_name = target_data.get('name', '').lower()
        if any(word in location_name for word in ['tower', 'mountain', 'ocean', 'desert']):
            base_difficulty = max(1, base_difficulty - 1)
        
        return min(5, base_difficulty)
    
    def generate_explanation(self, category, correct_answer, target_data):
        """Generate explanation for why an answer is correct"""
        location_name = target_data.get('name', 'this location')
        category_info = self.question_categories[category]
        correct_option = category_info['options'][correct_answer]
        
        explanations = {
            'shapes': f"{location_name} features {correct_option.lower()} architectural or natural forms.",
            'temperatures': f"The climate at {location_name} is typically {correct_option.lower()}.",
            'textures': f"The predominant surfaces at {location_name} are {correct_option.lower()}.",
            'feelings': f"{location_name} typically evokes a {correct_option.lower()} atmosphere.",
            'colors': f"The dominant visual impression at {location_name} consists of {correct_option.lower()}.",
            'sounds': f"The acoustic environment at {location_name} is characterized by {correct_option.lower()}.",
            'movement': f"The activity level at {location_name} is typically {correct_option.lower()}.",
            'scale': f"{location_name} creates an impression of {correct_option.lower()} proportions.",
            'materials': f"The primary materials at {location_name} are {correct_option.lower()}.",
            'time_period': f"{location_name} represents {correct_option.lower()} architecture or significance."
        }
        
        return explanations.get(category, f"The correct answer for {category} is {correct_option}.")
    
    def save_enhanced_questions(self, questions, target_id, npc_placement_id=None):
        """Save enhanced questions to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        question_ids = []
        for question in questions:
            cursor.execute('''
                INSERT INTO enhanced_questions (
                    target_id, npc_placement_id, category, question_text,
                    option_a, option_b, option_c, option_d, correct_answer,
                    difficulty_level, weight, explanation
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                target_id, npc_placement_id, question['category'], question['question_text'],
                question['options'][0], question['options'][1], 
                question['options'][2], question['options'][3],
                question['correct_answer'], question['difficulty_level'],
                question['weight'], question['explanation']
            ))
            
            question_ids.append(cursor.lastrowid)
        
        conn.commit()
        conn.close()
        
        return question_ids

class SmartGradingSystem:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
    
    def calculate_session_score(self, session_results):
        """Calculate comprehensive session score with multiple metrics"""
        if not session_results:
            return {
                'total_score': 0.0,
                'weighted_score': 0.0,
                'accuracy': 0.0,
                'category_breakdown': {},
                'psychic_indicators': {}
            }
        
        total_weight = sum(result['weight'] for result in session_results)
        weighted_correct = sum(result['weight'] for result in session_results if result['is_correct'])
        
        # Basic accuracy
        accuracy = len([r for r in session_results if r['is_correct']]) / len(session_results)
        
        # Weighted accuracy (accounts for question difficulty and category importance)
        weighted_accuracy = weighted_correct / total_weight if total_weight > 0 else 0
        
        # Category breakdown
        category_breakdown = self.analyze_category_performance(session_results)
        
        # Psychic indicators
        psychic_indicators = self.calculate_psychic_indicators(session_results)
        
        # Final scores
        base_score = accuracy * 100
        weighted_score = weighted_accuracy * 100
        
        # Bonus for consistency across categories
        consistency_bonus = self.calculate_consistency_bonus(category_breakdown)
        
        # Bonus for difficult questions
        difficulty_bonus = self.calculate_difficulty_bonus(session_results)
        
        total_score = weighted_score + consistency_bonus + difficulty_bonus
        
        return {
            'total_score': round(total_score, 2),
            'weighted_score': round(weighted_score, 2),
            'accuracy': round(accuracy * 100, 2),
            'base_score': round(base_score, 2),
            'consistency_bonus': round(consistency_bonus, 2),
            'difficulty_bonus': round(difficulty_bonus, 2),
            'category_breakdown': category_breakdown,
            'psychic_indicators': psychic_indicators
        }
    
    def analyze_category_performance(self, session_results):
        """Analyze performance by question category"""
        category_stats = {}
        
        for result in session_results:
            category = result['category']
            if category not in category_stats:
                category_stats[category] = {
                    'total': 0,
                    'correct': 0,
                    'weight_total': 0.0,
                    'weight_correct': 0.0
                }
            
            category_stats[category]['total'] += 1
            category_stats[category]['weight_total'] += result['weight']
            
            if result['is_correct']:
                category_stats[category]['correct'] += 1
                category_stats[category]['weight_correct'] += result['weight']
        
        # Calculate percentages
        for category, stats in category_stats.items():
            stats['accuracy'] = (stats['correct'] / stats['total']) * 100 if stats['total'] > 0 else 0
            stats['weighted_accuracy'] = (stats['weight_correct'] / stats['weight_total']) * 100 if stats['weight_total'] > 0 else 0
        
        return category_stats
    
    def calculate_psychic_indicators(self, session_results):
        """Calculate indicators that might suggest psychic ability"""
        indicators = {}
        
        # Response time analysis (faster responses on correct answers might indicate intuition)
        correct_times = [r['response_time_seconds'] for r in session_results if r['is_correct'] and r.get('response_time_seconds')]
        incorrect_times = [r['response_time_seconds'] for r in session_results if not r['is_correct'] and r.get('response_time_seconds')]
        
        if correct_times and incorrect_times:
            avg_correct_time = sum(correct_times) / len(correct_times)
            avg_incorrect_time = sum(incorrect_times) / len(incorrect_times)
            
            # Psychic indicator: correct answers given faster (intuitive responses)
            indicators['intuitive_response_ratio'] = avg_incorrect_time / avg_correct_time if avg_correct_time > 0 else 1.0
        
        # Confidence correlation (high confidence on correct answers)
        if any(r.get('confidence_level') for r in session_results):
            correct_confidence = [r['confidence_level'] for r in session_results if r['is_correct'] and r.get('confidence_level')]
            incorrect_confidence = [r['confidence_level'] for r in session_results if not r['is_correct'] and r.get('confidence_level')]
            
            if correct_confidence and incorrect_confidence:
                avg_correct_conf = sum(correct_confidence) / len(correct_confidence)
                avg_incorrect_conf = sum(incorrect_confidence) / len(incorrect_confidence)
                indicators['confidence_accuracy_correlation'] = avg_correct_conf / avg_incorrect_conf if avg_incorrect_conf > 0 else 1.0
        
        # Subjective category performance (feelings, sounds are harder to guess)
        subjective_categories = ['feelings', 'sounds', 'time_period']
        subjective_results = [r for r in session_results if r['category'] in subjective_categories]
        
        if subjective_results:
            subjective_accuracy = len([r for r in subjective_results if r['is_correct']]) / len(subjective_results)
            indicators['subjective_accuracy'] = subjective_accuracy * 100
        
        # Pattern detection (avoiding obvious patterns in answers)
        answer_pattern = [r['player_answer'] for r in session_results]
        pattern_score = self.calculate_pattern_avoidance(answer_pattern)
        indicators['pattern_avoidance'] = pattern_score
        
        return indicators
    
    def calculate_consistency_bonus(self, category_breakdown):
        """Calculate bonus for consistent performance across categories"""
        if not category_breakdown:
            return 0.0
        
        accuracies = [stats['weighted_accuracy'] for stats in category_breakdown.values()]
        
        if len(accuracies) < 2:
            return 0.0
        
        # Calculate standard deviation
        mean_accuracy = sum(accuracies) / len(accuracies)
        variance = sum((acc - mean_accuracy) ** 2 for acc in accuracies) / len(accuracies)
        std_dev = math.sqrt(variance)
        
        # Lower standard deviation = more consistent = higher bonus
        max_bonus = 10.0
        consistency_bonus = max(0, max_bonus - (std_dev / 10))
        
        return consistency_bonus
    
    def calculate_difficulty_bonus(self, session_results):
        """Calculate bonus for correctly answering difficult questions"""
        difficulty_bonus = 0.0
        
        for result in session_results:
            if result['is_correct']:
                difficulty_level = result.get('difficulty_level', 1)
                # Bonus increases exponentially with difficulty
                difficulty_bonus += (difficulty_level - 1) * 2.0
        
        return difficulty_bonus
    
    def calculate_pattern_avoidance(self, answer_sequence):
        """Calculate how well player avoids obvious answer patterns"""
        if len(answer_sequence) < 3:
            return 50.0  # Neutral score for short sequences
        
        # Check for obvious patterns
        pattern_penalties = 0
        
        # All same answer
        if len(set(answer_sequence)) == 1:
            pattern_penalties += 30
        
        # Simple alternating pattern
        if len(answer_sequence) >= 4:
            alternating = all(answer_sequence[i] != answer_sequence[i+1] for i in range(len(answer_sequence)-1))
            if alternating:
                pattern_penalties += 20
        
        # Sequential pattern (0,1,2,3 or 3,2,1,0)
        if answer_sequence == list(range(len(answer_sequence))) or answer_sequence == list(range(len(answer_sequence)-1, -1, -1)):
            pattern_penalties += 25
        
        # Return score (100 = no patterns, 0 = obvious patterns)
        return max(0, 100 - pattern_penalties)
    
    def save_session_results(self, session_id, player_id, target_id, npc_placement_id, question_results):
        """Save detailed session results to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for result in question_results:
            cursor.execute('''
                INSERT INTO enhanced_session_results (
                    session_id, player_id, target_id, npc_placement_id, question_id,
                    player_answer, correct_answer, is_correct, partial_credit,
                    response_time_seconds, confidence_level, category, weight
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id, player_id, target_id, npc_placement_id, result['question_id'],
                result['player_answer'], result['correct_answer'], result['is_correct'],
                result.get('partial_credit', 0.0), result.get('response_time_seconds'),
                result.get('confidence_level'), result['category'], result['weight']
            ))
        
        conn.commit()
        conn.close()
    
    def update_player_profile(self, player_id, session_score):
        """Update player's psychic profile based on session results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get existing profile
        cursor.execute("SELECT * FROM player_psychic_profiles WHERE player_id = ?", (player_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing profile
            columns = [description[0] for description in cursor.description]
            profile = dict(zip(columns, existing))
            
            # Update statistics
            total_sessions = profile['total_sessions'] + 1
            new_accuracy = ((profile['overall_accuracy'] * profile['total_sessions']) + session_score['accuracy']) / total_sessions
            new_weighted_score = ((profile['weighted_score'] * profile['total_sessions']) + session_score['weighted_score']) / total_sessions
            
            # Update category strengths/weaknesses
            category_data = json.loads(profile['category_strengths'] or '{}')
            for category, stats in session_score['category_breakdown'].items():
                if category not in category_data:
                    category_data[category] = {'sessions': 0, 'total_accuracy': 0.0}
                
                category_data[category]['sessions'] += 1
                category_data[category]['total_accuracy'] = (
                    (category_data[category]['total_accuracy'] * (category_data[category]['sessions'] - 1)) + 
                    stats['weighted_accuracy']
                ) / category_data[category]['sessions']
            
            # Calculate psychic gift score
            psychic_gift_score = self.calculate_psychic_gift_score(session_score, new_accuracy, total_sessions)
            
            cursor.execute('''
                UPDATE player_psychic_profiles SET
                    total_sessions = ?, overall_accuracy = ?, weighted_score = ?,
                    category_strengths = ?, psychic_gift_score = ?, last_updated = CURRENT_TIMESTAMP
                WHERE player_id = ?
            ''', (
                total_sessions, new_accuracy, new_weighted_score,
                json.dumps(category_data), psychic_gift_score, player_id
            ))
        else:
            # Create new profile
            psychic_gift_score = self.calculate_psychic_gift_score(session_score, session_score['accuracy'], 1)
            
            cursor.execute('''
                INSERT INTO player_psychic_profiles (
                    player_id, total_sessions, overall_accuracy, weighted_score,
                    category_strengths, psychic_gift_score
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                player_id, 1, session_score['accuracy'], session_score['weighted_score'],
                json.dumps(session_score['category_breakdown']), psychic_gift_score
            ))
        
        conn.commit()
        conn.close()
    
    def calculate_psychic_gift_score(self, session_score, overall_accuracy, total_sessions):
        """Calculate overall psychic gift score (0-100)"""
        base_score = overall_accuracy
        
        # Bonus for consistency
        consistency_factor = session_score.get('consistency_bonus', 0) / 10.0
        
        # Bonus for subjective category performance
        psychic_indicators = session_score.get('psychic_indicators', {})
        subjective_bonus = psychic_indicators.get('subjective_accuracy', 50) - 50  # Above 50% is bonus
        
        # Bonus for pattern avoidance (indicates genuine responses vs. gaming)
        pattern_bonus = (psychic_indicators.get('pattern_avoidance', 50) - 50) / 5.0
        
        # Experience factor (more sessions = more reliable score)
        experience_factor = min(1.0, total_sessions / 20.0)  # Full weight after 20 sessions
        
        psychic_score = (base_score + consistency_factor + subjective_bonus + pattern_bonus) * experience_factor
        
        return min(100.0, max(0.0, psychic_score))

# Example usage and testing
if __name__ == "__main__":
    # Test the enhanced question generation
    generator = EnhancedQuestionGenerator()
    grader = SmartGradingSystem()
    
    # Sample target data
    sample_target = {
        'id': 1,
        'name': 'Eiffel Tower',
        'latitude': 48.8584,
        'longitude': 2.2945,
        'country': 'France',
        'category': 'historical'
    }
    
    # Generate questions
    questions = generator.generate_enhanced_questions(sample_target)
    
    print("Generated Enhanced Questions:")
    for i, q in enumerate(questions):
        print(f"\n{i+1}. {q['question_text']}")
        for j, option in enumerate(q['options']):
            marker = "✓" if j == q['correct_answer'] else " "
            print(f"   {marker} {chr(65+j)}. {option}")
        print(f"   Category: {q['category']}, Weight: {q['weight']}, Difficulty: {q['difficulty_level']}")
        print(f"   Explanation: {q['explanation']}")
    
    # Simulate session results
    sample_results = []
    for i, q in enumerate(questions):
        result = {
            'question_id': i+1,
            'player_answer': random.randint(0, 3),
            'correct_answer': q['correct_answer'],
            'is_correct': random.choice([True, False]),
            'category': q['category'],
            'weight': q['weight'],
            'difficulty_level': q['difficulty_level'],
            'response_time_seconds': random.uniform(5.0, 30.0),
            'confidence_level': random.randint(1, 5)
        }
        sample_results.append(result)
    
    # Calculate scores
    session_score = grader.calculate_session_score(sample_results)
    
    print(f"\n\nSession Scoring Results:")
    print(f"Total Score: {session_score['total_score']}")
    print(f"Weighted Score: {session_score['weighted_score']}")
    print(f"Base Accuracy: {session_score['accuracy']}%")
    print(f"Consistency Bonus: {session_score['consistency_bonus']}")
    print(f"Difficulty Bonus: {session_score['difficulty_bonus']}")
    
    print(f"\nCategory Breakdown:")
    for category, stats in session_score['category_breakdown'].items():
        print(f"  {category}: {stats['accuracy']:.1f}% ({stats['correct']}/{stats['total']})")
    
    print(f"\nPsychic Indicators:")
    for indicator, value in session_score['psychic_indicators'].items():
        print(f"  {indicator}: {value:.2f}")

