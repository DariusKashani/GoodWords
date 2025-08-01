"""
Full Bible API Integration for Comprehensive Moral Analysis
Demonstrates how to fetch and analyze the complete Bible text
"""

import requests
import json
import time
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

class CompleteBibleAnalyzer:
    """
    Comprehensive Bible analyzer using real API data
    """
    
    def __init__(self):
        # API options:
        # 1. API.Bible (https://scripture.api.bible/) - requires registration
        # 2. Bible API (https://bible-api.com/) - free, no registration
        # 3. ESV API (https://api.esv.org/) - requires registration
        
        self.base_url = "https://bible-api.com/"  # Free API, no key needed
        self.book_order = self.get_canonical_order()
        self.moral_keywords = {
            'love': ['love', 'loves', 'loved', 'loving', 'beloved', 'charity'],
            'mercy': ['mercy', 'merciful', 'compassion', 'compassionate', 'pity', 'grace', 'gracious'],
            'justice': ['justice', 'just', 'judge', 'judgment', 'righteous', 'righteousness', 'equity'],
            'faith': ['faith', 'faithful', 'believe', 'belief', 'trust', 'trusting'],
            'obedience': ['obey', 'obedient', 'obedience', 'commandment', 'command', 'follow'],
            'forgiveness': ['forgive', 'forgiveness', 'forgiven', 'pardon', 'pardoned'],
            'humility': ['humble', 'humility', 'meek', 'meekness', 'lowly'],
            'wisdom': ['wisdom', 'wise', 'understanding', 'knowledge', 'insight'],
            'peace': ['peace', 'peaceful', 'harmony', 'reconcile', 'reconciliation'],
            'hope': ['hope', 'hopeful', 'hoping', 'expectation'],
            'patience': ['patient', 'patience', 'endure', 'endurance', 'persevere'],
            'sin': ['sin', 'sins', 'sinful', 'iniquity', 'transgression', 'evil', 'wicked'],
            'salvation': ['save', 'saved', 'salvation', 'redeem', 'redemption', 'rescue'],
            'holy': ['holy', 'holiness', 'sacred', 'sanctify', 'consecrate', 'pure'],
            'fear': ['fear', 'afraid', 'terror', 'dread', 'frighten'],
            'anger': ['anger', 'angry', 'wrath', 'fury', 'rage'],
            'joy': ['joy', 'joyful', 'rejoice', 'gladness', 'happy', 'happiness']
        }
        
    def get_canonical_order(self):
        """Get the canonical order of Bible books with metadata"""
        return {
            # Old Testament
            'Genesis': {'order': 1, 'period': 'Torah', 'year': -1400},
            'Exodus': {'order': 2, 'period': 'Torah', 'year': -1400},
            'Leviticus': {'order': 3, 'period': 'Torah', 'year': -1400},
            'Numbers': {'order': 4, 'period': 'Torah', 'year': -1400},
            'Deuteronomy': {'order': 5, 'period': 'Torah', 'year': -1400},
            'Joshua': {'order': 6, 'period': 'History', 'year': -1200},
            'Judges': {'order': 7, 'period': 'History', 'year': -1200},
            'Ruth': {'order': 8, 'period': 'History', 'year': -1100},
            '1 Samuel': {'order': 9, 'period': 'History', 'year': -1050},
            '2 Samuel': {'order': 10, 'period': 'History', 'year': -1000},
            '1 Kings': {'order': 11, 'period': 'History', 'year': -950},
            '2 Kings': {'order': 12, 'period': 'History', 'year': -850},
            'Job': {'order': 18, 'period': 'Wisdom', 'year': -600},
            'Psalms': {'order': 19, 'period': 'Wisdom', 'year': -1000},
            'Proverbs': {'order': 20, 'period': 'Wisdom', 'year': -900},
            'Ecclesiastes': {'order': 21, 'period': 'Wisdom', 'year': -400},
            'Isaiah': {'order': 23, 'period': 'Major Prophets', 'year': -700},
            'Jeremiah': {'order': 24, 'period': 'Major Prophets', 'year': -600},
            'Ezekiel': {'order': 26, 'period': 'Major Prophets', 'year': -580},
            'Daniel': {'order': 27, 'period': 'Major Prophets', 'year': -550},
            'Hosea': {'order': 28, 'period': 'Minor Prophets', 'year': -750},
            'Joel': {'order': 29, 'period': 'Minor Prophets', 'year': -800},
            'Amos': {'order': 30, 'period': 'Minor Prophets', 'year': -760},
            'Jonah': {'order': 32, 'period': 'Minor Prophets', 'year': -780},
            'Micah': {'order': 33, 'period': 'Minor Prophets', 'year': -700},
            'Malachi': {'order': 39, 'period': 'Minor Prophets', 'year': -430},
            # New Testament
            'Matthew': {'order': 40, 'period': 'Gospels', 'year': 50},
            'Mark': {'order': 41, 'period': 'Gospels', 'year': 45},
            'Luke': {'order': 42, 'period': 'Gospels', 'year': 60},
            'John': {'order': 43, 'period': 'Gospels', 'year': 90},
            'Acts': {'order': 44, 'period': 'History', 'year': 62},
            'Romans': {'order': 45, 'period': 'Pauline', 'year': 57},
            '1 Corinthians': {'order': 46, 'period': 'Pauline', 'year': 55},
            '2 Corinthians': {'order': 47, 'period': 'Pauline', 'year': 56},
            'Galatians': {'order': 48, 'period': 'Pauline', 'year': 49},
            'Ephesians': {'order': 49, 'period': 'Pauline', 'year': 62},
            'Philippians': {'order': 50, 'period': 'Pauline', 'year': 62},
            'Colossians': {'order': 51, 'period': 'Pauline', 'year': 62},
            '1 Timothy': {'order': 54, 'period': 'Pauline', 'year': 64},
            'James': {'order': 59, 'period': 'General', 'year': 48},
            '1 Peter': {'order': 60, 'period': 'General', 'year': 64},
            '1 John': {'order': 62, 'period': 'General', 'year': 90},
            'Revelation': {'order': 66, 'period': 'Apocalyptic', 'year': 95}
        }
    
    def fetch_book(self, book_name: str):
        """Fetch a complete book from the Bible API"""
        try:
            # Handle book name formatting - the API expects lowercase with + for spaces
            formatted_book = book_name.lower().replace(' ', '+')
            # For numbered books, use format like "1+corinthians"
            url = f"{self.base_url}{formatted_book}"
            
            print(f"Fetching from: {url}")
            response = requests.get(url)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error fetching {book_name}: {response.status_code}")
                # Try alternative format for numbered books
                if book_name[0].isdigit():
                    alt_book = book_name.replace(' ', '')
                    url = f"{self.base_url}{alt_book.lower()}"
                    print(f"Trying alternative: {url}")
                    response = requests.get(url)
                    if response.status_code == 200:
                        return response.json()
                return None
                
        except Exception as e:
            print(f"Error fetching {book_name}: {str(e)}")
            return None
    
    def analyze_text_morality(self, text: str) -> Dict[str, float]:
        """Analyze moral keyword frequency in text"""
        text_lower = text.lower()
        word_count = len(text_lower.split())
        
        scores = {}
        for concept, keywords in self.moral_keywords.items():
            count = sum(text_lower.count(keyword) for keyword in keywords)
            scores[concept] = count / word_count if word_count > 0 else 0
            
        return scores
    
    def create_moral_timeline_data(self, books_to_analyze: List[str] = None):
        """Create comprehensive moral timeline data from Bible books"""
        
        if books_to_analyze is None:
            # Sample key books for demo
            books_to_analyze = [
                'Genesis', 'Exodus', 'Deuteronomy',  # Torah
                'Psalms', 'Proverbs',  # Wisdom
                'Isaiah', 'Jeremiah',  # Major Prophets  
                'Matthew', 'John',  # Gospels
                'Romans', '1 Corinthians',  # Paul
                'James', '1 John',  # General
                'Revelation'  # Apocalyptic
            ]
        
        timeline_data = []
        
        for book in books_to_analyze:
            print(f"Analyzing {book}...")
            
            # Fetch book data
            book_data = self.fetch_book(book)
            if not book_data:
                continue
                
            # Extract text
            text = book_data.get('text', '')
            
            # Analyze moral dimensions
            moral_scores = self.analyze_text_morality(text)
            
            # Get metadata
            book_info = self.book_order.get(book, {})
            
            timeline_data.append({
                'book': book,
                'period': book_info.get('period', 'Unknown'),
                'year': book_info.get('year', 0),
                'order': book_info.get('order', 0),
                'scores': moral_scores,
                'word_count': len(text.split()),
                'love_justice_ratio': moral_scores['love'] / (moral_scores['justice'] + 0.001)
            })
            
            # Be respectful of API limits
            time.sleep(0.5)
        
        return timeline_data
    
    def export_analysis(self, timeline_data: List[Dict], filename: str = 'bible_moral_analysis.json'):
        """Export analysis results to JSON"""
        
        # Calculate period averages
        period_averages = {}
        for item in timeline_data:
            period = item['period']
            if period not in period_averages:
                period_averages[period] = {'books': [], 'scores': {}}
            
            period_averages[period]['books'].append(item['book'])
            for concept, score in item['scores'].items():
                if concept not in period_averages[period]['scores']:
                    period_averages[period]['scores'][concept] = []
                period_averages[period]['scores'][concept].append(score)
        
        # Calculate averages
        for period in period_averages:
            avg_scores = {}
            for concept, scores in period_averages[period]['scores'].items():
                avg_scores[concept] = np.mean(scores)
            period_averages[period]['average_scores'] = avg_scores
        
        # Export results
        export_data = {
            'analysis_date': str(datetime.now()),
            'books_analyzed': len(timeline_data),
            'timeline_data': timeline_data,
            'period_averages': period_averages,
            'insights': self.generate_insights(timeline_data, period_averages)
        }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
            
        return export_data
    
    def generate_insights(self, timeline_data: List[Dict], period_averages: Dict) -> Dict:
        """Generate insights from the moral analysis"""
        
        insights = {
            'love_evolution': self.track_concept_evolution('love', timeline_data),
            'justice_evolution': self.track_concept_evolution('justice', timeline_data),
            'ot_vs_nt': self.compare_testaments(period_averages),
            'moral_shifts': self.identify_major_shifts(timeline_data)
        }
        
        return insights
    
    def track_concept_evolution(self, concept: str, timeline_data: List[Dict]) -> Dict:
        """Track how a specific moral concept evolves over time"""
        evolution = []
        
        for item in sorted(timeline_data, key=lambda x: x['year']):
            evolution.append({
                'book': item['book'],
                'year': item['year'],
                'score': item['scores'].get(concept, 0)
            })
            
        trend = 'unknown'
        if len(evolution) >= 2:
            trend = 'increasing' if evolution[-1]['score'] > evolution[0]['score'] else 'decreasing'
            
        return {
            'concept': concept,
            'evolution': evolution,
            'trend': trend
        }
    
    def compare_testaments(self, period_averages: Dict) -> Dict:
        """Compare Old Testament vs New Testament moral emphasis"""
        
        ot_periods = ['Torah', 'History', 'Wisdom', 'Major Prophets', 'Minor Prophets']
        nt_periods = ['Gospels', 'Pauline', 'General', 'Apocalyptic']
        
        ot_scores = {}
        nt_scores = {}
        
        for period, data in period_averages.items():
            if period in ot_periods:
                for concept, score in data.get('average_scores', {}).items():
                    if concept not in ot_scores:
                        ot_scores[concept] = []
                    ot_scores[concept].append(score)
                    
            elif period in nt_periods:
                for concept, score in data.get('average_scores', {}).items():
                    if concept not in nt_scores:
                        nt_scores[concept] = []
                    nt_scores[concept].append(score)
        
        comparison = {}
        for concept in ot_scores:
            if concept in nt_scores:
                ot_avg = np.mean(ot_scores[concept])
                nt_avg = np.mean(nt_scores[concept])
                comparison[concept] = {
                    'old_testament': ot_avg,
                    'new_testament': nt_avg,
                    'change': nt_avg - ot_avg,
                    'percent_change': ((nt_avg - ot_avg) / ot_avg * 100) if ot_avg > 0 else 0
                }
                
        return comparison
    
    def identify_major_shifts(self, timeline_data: List[Dict]) -> List[Dict]:
        """Identify major shifts in moral emphasis"""
        
        shifts = []
        sorted_data = sorted(timeline_data, key=lambda x: x['year'])
        
        for i in range(1, len(sorted_data)):
            prev = sorted_data[i-1]
            curr = sorted_data[i]
            
            # Check for significant changes in love/justice ratio
            ratio_change = curr['love_justice_ratio'] - prev['love_justice_ratio']
            
            if abs(ratio_change) > 0.5:  # Significant shift threshold
                shifts.append({
                    'from': prev['book'],
                    'to': curr['book'],
                    'year_from': prev['year'],
                    'year_to': curr['year'],
                    'ratio_change': ratio_change,
                    'interpretation': 'Shift toward love/mercy' if ratio_change > 0 else 'Shift toward justice/law'
                })
                
        return shifts

from datetime import datetime

# Example usage
if __name__ == "__main__":
    print("📖 Complete Bible Moral Analysis")
    print("=" * 50)
    
    analyzer = CompleteBibleAnalyzer()
    
    # Analyze key books
    print("\n📊 Fetching and analyzing Bible books...")
    timeline_data = analyzer.create_moral_timeline_data()
    
    # Export results
    print("\n💾 Exporting analysis...")
    results = analyzer.export_analysis(timeline_data)
    
    # Print summary
    print("\n📈 Analysis Summary:")
    print(f"Books analyzed: {results['books_analyzed']}")
    
    print("\n🔄 Old vs New Testament Comparison:")
    comparison = results['insights']['ot_vs_nt']
    for concept, data in sorted(comparison.items(), key=lambda x: abs(x[1]['percent_change']), reverse=True)[:5]:
        print(f"\n{concept.title()}:")
        print(f"  Old Testament: {data['old_testament']:.4f}")
        print(f"  New Testament: {data['new_testament']:.4f}")
        print(f"  Change: {data['percent_change']:.1f}%")
    
    print("\n✅ Complete analysis saved to bible_moral_analysis.json")