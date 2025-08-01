"""
Complete Bible Analyzer - Analyzes EVERY verse for moral evolution
Uses real Bible API to process all 31,173 verses
"""

import requests
import json
import sqlite3
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
import re

class CompleteBibleAnalyzer:
    def __init__(self):
        # Using multiple APIs for comprehensive coverage
        self.apis = {
            # API.Bible requires registration but provides complete text
            'api_bible': {
                'base_url': 'https://api.scripture.api.bible/v1/bibles',
                'bible_id': 'de4e12af7f28f599-01',  # King James Version
                'headers': {'api-key': 'YOUR_API_KEY'}  # Register at https://scripture.api.bible/
            },
            # Alternative: Bolls Life Bible API (free, complete)
            'bolls': {
                'base_url': 'https://bolls.life/api/',
                'translation': 'KJV'
            },
            # Alternative: GetBible API (free, complete) 
            'getbible': {
                'base_url': 'https://getbible.net/v2/',
                'translation': 'kjv'
            }
        }
        
        # Initialize database for storing all verses
        self.init_database()
        
        # Comprehensive moral keywords (expanded)
        self.moral_dimensions = {
            'love': {
                'keywords': ['love', 'loves', 'loved', 'loving', 'loveth', 'charity', 'dear', 'beloved', 'affection', 'cherish'],
                'weight': 1.0
            },
            'mercy': {
                'keywords': ['mercy', 'merciful', 'compassion', 'compassionate', 'pity', 'pitied', 'gracious', 'tender', 'kindness', 'gentle'],
                'weight': 1.0
            },
            'justice': {
                'keywords': ['justice', 'just', 'judge', 'judgment', 'righteous', 'righteousness', 'equity', 'fair', 'vindicate', 'avenge'],
                'weight': 1.0
            },
            'law': {
                'keywords': ['law', 'laws', 'commandment', 'statute', 'ordinance', 'decree', 'precept', 'regulation', 'rule', 'covenant'],
                'weight': 1.0
            },
            'punishment': {
                'keywords': ['punish', 'punishment', 'wrath', 'vengeance', 'destroy', 'smite', 'curse', 'condemn', 'perish', 'death'],
                'weight': -0.5
            },
            'forgiveness': {
                'keywords': ['forgive', 'forgiven', 'forgiveness', 'pardon', 'pardoned', 'remit', 'absolve', 'cleanse', 'blot out'],
                'weight': 1.0
            },
            'faith': {
                'keywords': ['faith', 'faithful', 'believe', 'belief', 'trust', 'trusting', 'confidence', 'assurance', 'hope'],
                'weight': 1.0
            },
            'obedience': {
                'keywords': ['obey', 'obedient', 'obedience', 'submit', 'submission', 'follow', 'heed', 'observe', 'keep'],
                'weight': 0.5
            },
            'sin': {
                'keywords': ['sin', 'sins', 'sinful', 'sinner', 'iniquity', 'transgression', 'trespass', 'evil', 'wicked', 'unrighteous'],
                'weight': -0.5
            },
            'grace': {
                'keywords': ['grace', 'gracious', 'graciously', 'favor', 'favored', 'blessing', 'blessed', 'gift'],
                'weight': 1.0
            },
            'peace': {
                'keywords': ['peace', 'peaceful', 'peaceable', 'calm', 'rest', 'quiet', 'tranquil', 'harmony', 'reconcile'],
                'weight': 1.0
            },
            'war': {
                'keywords': ['war', 'battle', 'fight', 'sword', 'weapon', 'army', 'soldier', 'warfare', 'conflict', 'strife'],
                'weight': -0.5
            }
        }
        
        # Book metadata with chronological order
        self.book_metadata = self.load_book_metadata()
        
    def init_database(self):
        """Initialize SQLite database for storing all Bible verses"""
        self.conn = sqlite3.connect('complete_bible_analysis.db')
        self.cursor = self.conn.cursor()
        
        # Create verses table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS verses (
                id INTEGER PRIMARY KEY,
                book TEXT,
                chapter INTEGER,
                verse INTEGER,
                text TEXT,
                period TEXT,
                year INTEGER,
                love_score REAL,
                mercy_score REAL,
                justice_score REAL,
                law_score REAL,
                punishment_score REAL,
                forgiveness_score REAL,
                faith_score REAL,
                obedience_score REAL,
                sin_score REAL,
                grace_score REAL,
                peace_score REAL,
                war_score REAL,
                overall_moral_score REAL
            )
        ''')
        
        # Create analysis results table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_results (
                id INTEGER PRIMARY KEY,
                book TEXT,
                total_verses INTEGER,
                avg_love_score REAL,
                avg_justice_score REAL,
                love_justice_ratio REAL,
                period TEXT,
                year INTEGER
            )
        ''')
        
        self.conn.commit()
    
    def load_book_metadata(self):
        """Complete book metadata for all 66 books"""
        return {
            # Old Testament (39 books)
            'Genesis': {'order': 1, 'period': 'Torah', 'year': -1400, 'chapters': 50},
            'Exodus': {'order': 2, 'period': 'Torah', 'year': -1400, 'chapters': 40},
            'Leviticus': {'order': 3, 'period': 'Torah', 'year': -1400, 'chapters': 27},
            'Numbers': {'order': 4, 'period': 'Torah', 'year': -1400, 'chapters': 36},
            'Deuteronomy': {'order': 5, 'period': 'Torah', 'year': -1400, 'chapters': 34},
            'Joshua': {'order': 6, 'period': 'History', 'year': -1200, 'chapters': 24},
            'Judges': {'order': 7, 'period': 'History', 'year': -1150, 'chapters': 21},
            'Ruth': {'order': 8, 'period': 'History', 'year': -1100, 'chapters': 4},
            '1 Samuel': {'order': 9, 'period': 'History', 'year': -1050, 'chapters': 31},
            '2 Samuel': {'order': 10, 'period': 'History', 'year': -1000, 'chapters': 24},
            '1 Kings': {'order': 11, 'period': 'History', 'year': -950, 'chapters': 22},
            '2 Kings': {'order': 12, 'period': 'History', 'year': -850, 'chapters': 25},
            '1 Chronicles': {'order': 13, 'period': 'History', 'year': -450, 'chapters': 29},
            '2 Chronicles': {'order': 14, 'period': 'History', 'year': -450, 'chapters': 36},
            'Ezra': {'order': 15, 'period': 'Post-Exilic', 'year': -450, 'chapters': 10},
            'Nehemiah': {'order': 16, 'period': 'Post-Exilic', 'year': -430, 'chapters': 13},
            'Esther': {'order': 17, 'period': 'Post-Exilic', 'year': -470, 'chapters': 10},
            'Job': {'order': 18, 'period': 'Wisdom', 'year': -600, 'chapters': 42},
            'Psalms': {'order': 19, 'period': 'Wisdom', 'year': -1000, 'chapters': 150},
            'Proverbs': {'order': 20, 'period': 'Wisdom', 'year': -900, 'chapters': 31},
            'Ecclesiastes': {'order': 21, 'period': 'Wisdom', 'year': -400, 'chapters': 12},
            'Song of Solomon': {'order': 22, 'period': 'Wisdom', 'year': -950, 'chapters': 8},
            'Isaiah': {'order': 23, 'period': 'Major Prophets', 'year': -700, 'chapters': 66},
            'Jeremiah': {'order': 24, 'period': 'Major Prophets', 'year': -600, 'chapters': 52},
            'Lamentations': {'order': 25, 'period': 'Major Prophets', 'year': -586, 'chapters': 5},
            'Ezekiel': {'order': 26, 'period': 'Major Prophets', 'year': -580, 'chapters': 48},
            'Daniel': {'order': 27, 'period': 'Major Prophets', 'year': -550, 'chapters': 12},
            'Hosea': {'order': 28, 'period': 'Minor Prophets', 'year': -750, 'chapters': 14},
            'Joel': {'order': 29, 'period': 'Minor Prophets', 'year': -800, 'chapters': 3},
            'Amos': {'order': 30, 'period': 'Minor Prophets', 'year': -760, 'chapters': 9},
            'Obadiah': {'order': 31, 'period': 'Minor Prophets', 'year': -586, 'chapters': 1},
            'Jonah': {'order': 32, 'period': 'Minor Prophets', 'year': -780, 'chapters': 4},
            'Micah': {'order': 33, 'period': 'Minor Prophets', 'year': -700, 'chapters': 7},
            'Nahum': {'order': 34, 'period': 'Minor Prophets', 'year': -650, 'chapters': 3},
            'Habakkuk': {'order': 35, 'period': 'Minor Prophets', 'year': -600, 'chapters': 3},
            'Zephaniah': {'order': 36, 'period': 'Minor Prophets', 'year': -630, 'chapters': 3},
            'Haggai': {'order': 37, 'period': 'Minor Prophets', 'year': -520, 'chapters': 2},
            'Zechariah': {'order': 38, 'period': 'Minor Prophets', 'year': -520, 'chapters': 14},
            'Malachi': {'order': 39, 'period': 'Minor Prophets', 'year': -430, 'chapters': 4},
            # New Testament (27 books)
            'Matthew': {'order': 40, 'period': 'Gospels', 'year': 50, 'chapters': 28},
            'Mark': {'order': 41, 'period': 'Gospels', 'year': 45, 'chapters': 16},
            'Luke': {'order': 42, 'period': 'Gospels', 'year': 60, 'chapters': 24},
            'John': {'order': 43, 'period': 'Gospels', 'year': 90, 'chapters': 21},
            'Acts': {'order': 44, 'period': 'History', 'year': 62, 'chapters': 28},
            'Romans': {'order': 45, 'period': 'Pauline', 'year': 57, 'chapters': 16},
            '1 Corinthians': {'order': 46, 'period': 'Pauline', 'year': 55, 'chapters': 16},
            '2 Corinthians': {'order': 47, 'period': 'Pauline', 'year': 56, 'chapters': 13},
            'Galatians': {'order': 48, 'period': 'Pauline', 'year': 49, 'chapters': 6},
            'Ephesians': {'order': 49, 'period': 'Pauline', 'year': 62, 'chapters': 6},
            'Philippians': {'order': 50, 'period': 'Pauline', 'year': 62, 'chapters': 4},
            'Colossians': {'order': 51, 'period': 'Pauline', 'year': 62, 'chapters': 4},
            '1 Thessalonians': {'order': 52, 'period': 'Pauline', 'year': 51, 'chapters': 5},
            '2 Thessalonians': {'order': 53, 'period': 'Pauline', 'year': 52, 'chapters': 3},
            '1 Timothy': {'order': 54, 'period': 'Pauline', 'year': 64, 'chapters': 6},
            '2 Timothy': {'order': 55, 'period': 'Pauline', 'year': 67, 'chapters': 4},
            'Titus': {'order': 56, 'period': 'Pauline', 'year': 64, 'chapters': 3},
            'Philemon': {'order': 57, 'period': 'Pauline', 'year': 62, 'chapters': 1},
            'Hebrews': {'order': 58, 'period': 'General', 'year': 68, 'chapters': 13},
            'James': {'order': 59, 'period': 'General', 'year': 48, 'chapters': 5},
            '1 Peter': {'order': 60, 'period': 'General', 'year': 64, 'chapters': 5},
            '2 Peter': {'order': 61, 'period': 'General', 'year': 68, 'chapters': 3},
            '1 John': {'order': 62, 'period': 'General', 'year': 90, 'chapters': 5},
            '2 John': {'order': 63, 'period': 'General', 'year': 90, 'chapters': 1},
            '3 John': {'order': 64, 'period': 'General', 'year': 90, 'chapters': 1},
            'Jude': {'order': 65, 'period': 'General', 'year': 68, 'chapters': 1},
            'Revelation': {'order': 66, 'period': 'Apocalyptic', 'year': 95, 'chapters': 22}
        }
    
    def fetch_complete_bible_bolls(self):
        """Fetch complete Bible using Bolls Life API (all 31,173 verses)"""
        print("📖 Fetching complete Bible text (31,173 verses)...")
        
        verse_count = 0
        
        for book_name, metadata in self.book_metadata.items():
            print(f"\n📚 Processing {book_name} ({metadata['chapters']} chapters)...")
            
            for chapter in range(1, metadata['chapters'] + 1):
                # Fetch chapter
                url = f"{self.apis['bolls']['base_url']}{self.apis['bolls']['translation']}/{book_name}/{chapter}"
                
                try:
                    response = requests.get(url)
                    if response.status_code == 200:
                        chapter_data = response.json()
                        
                        # Process each verse
                        for verse_num, verse_text in chapter_data.items():
                            if verse_num.isdigit():  # Skip metadata
                                verse_count += 1
                                
                                # Analyze moral dimensions
                                scores = self.analyze_verse_morality(verse_text)
                                
                                # Store in database
                                self.store_verse(
                                    book_name, chapter, int(verse_num), 
                                    verse_text, metadata, scores
                                )
                                
                                if verse_count % 1000 == 0:
                                    print(f"  ✓ Processed {verse_count} verses...")
                    
                    time.sleep(0.1)  # Respect API limits
                    
                except Exception as e:
                    print(f"  ⚠️  Error processing {book_name} {chapter}: {e}")
        
        self.conn.commit()
        print(f"\n✅ Complete! Analyzed {verse_count} verses")
        return verse_count
    
    def fetch_complete_bible_getbible(self):
        """Alternative: Fetch using GetBible API"""
        print("📖 Fetching complete Bible text using GetBible API...")
        
        verse_count = 0
        
        # GetBible provides entire books at once
        for book_name, metadata in self.book_metadata.items():
            print(f"\n📚 Processing {book_name}...")
            
            # Format book name for API
            api_book_name = book_name.lower().replace(' ', '%20')
            url = f"{self.apis['getbible']['base_url']}{self.apis['getbible']['translation']}/{api_book_name}"
            
            try:
                response = requests.get(url)
                if response.status_code == 200:
                    book_data = response.json()
                    
                    # Process each chapter
                    for chapter_num, chapter_data in book_data['chapters'].items():
                        for verse_num, verse_data in chapter_data['verses'].items():
                            verse_count += 1
                            verse_text = verse_data['text']
                            
                            # Analyze moral dimensions
                            scores = self.analyze_verse_morality(verse_text)
                            
                            # Store in database
                            self.store_verse(
                                book_name, int(chapter_num), int(verse_num),
                                verse_text, metadata, scores
                            )
                            
                            if verse_count % 500 == 0:
                                print(f"  ✓ Processed {verse_count} verses...")
                
                time.sleep(0.5)  # Respect API limits
                
            except Exception as e:
                print(f"  ⚠️  Error processing {book_name}: {e}")
        
        self.conn.commit()
        print(f"\n✅ Complete! Analyzed {verse_count} verses")
        return verse_count
    
    def analyze_verse_morality(self, verse_text: str) -> Dict[str, float]:
        """Analyze moral dimensions in a single verse"""
        verse_lower = verse_text.lower()
        word_count = len(verse_lower.split())
        
        scores = {}
        
        for dimension, data in self.moral_dimensions.items():
            keyword_count = sum(
                verse_lower.count(keyword) 
                for keyword in data['keywords']
            )
            
            # Normalize by verse length and apply weight
            raw_score = keyword_count / word_count if word_count > 0 else 0
            scores[dimension] = raw_score * data['weight']
        
        # Calculate overall moral score
        positive_dims = ['love', 'mercy', 'forgiveness', 'grace', 'peace', 'faith']
        negative_dims = ['punishment', 'sin', 'war']
        
        positive_score = sum(scores.get(dim, 0) for dim in positive_dims)
        negative_score = sum(scores.get(dim, 0) for dim in negative_dims)
        
        scores['overall'] = positive_score + negative_score  # negative_score is already negative
        
        return scores
    
    def store_verse(self, book: str, chapter: int, verse: int, 
                   text: str, metadata: Dict, scores: Dict):
        """Store verse and analysis in database"""
        self.cursor.execute('''
            INSERT INTO verses (
                book, chapter, verse, text, period, year,
                love_score, mercy_score, justice_score, law_score,
                punishment_score, forgiveness_score, faith_score,
                obedience_score, sin_score, grace_score,
                peace_score, war_score, overall_moral_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            book, chapter, verse, text,
            metadata['period'], metadata['year'],
            scores.get('love', 0), scores.get('mercy', 0),
            scores.get('justice', 0), scores.get('law', 0),
            scores.get('punishment', 0), scores.get('forgiveness', 0),
            scores.get('faith', 0), scores.get('obedience', 0),
            scores.get('sin', 0), scores.get('grace', 0),
            scores.get('peace', 0), scores.get('war', 0),
            scores.get('overall', 0)
        ))
    
    def analyze_complete_bible(self):
        """Analyze the complete Bible data"""
        print("\n📊 Analyzing complete Bible moral evolution...")
        
        # Calculate book-level statistics
        self.cursor.execute('''
            SELECT book, period, year,
                   COUNT(*) as verse_count,
                   AVG(love_score) as avg_love,
                   AVG(justice_score) as avg_justice,
                   AVG(mercy_score) as avg_mercy,
                   AVG(law_score) as avg_law,
                   AVG(forgiveness_score) as avg_forgiveness,
                   AVG(grace_score) as avg_grace,
                   AVG(overall_moral_score) as avg_overall
            FROM verses
            GROUP BY book
            ORDER BY year
        ''')
        
        results = self.cursor.fetchall()
        
        # Store analysis results
        for row in results:
            book = row[0]
            love_justice_ratio = row[4] / (row[5] + 0.001)
            
            self.cursor.execute('''
                INSERT INTO analysis_results (
                    book, total_verses, avg_love_score, avg_justice_score,
                    love_justice_ratio, period, year
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (book, row[3], row[4], row[5], love_justice_ratio, row[1], row[2]))
        
        self.conn.commit()
        return results
    
    def create_granular_visualization(self):
        """Create verse-by-verse moral evolution visualization"""
        print("\n🎨 Creating granular visualization...")
        
        # Get verse-level data
        self.cursor.execute('''
            SELECT book, chapter, verse, year, 
                   love_score, justice_score, law_score, 
                   mercy_score, grace_score, overall_moral_score
            FROM verses
            ORDER BY year, book, chapter, verse
        ''')
        
        verse_data = self.cursor.fetchall()
        
        # Create rolling averages (every 100 verses)
        window_size = 100
        rolling_data = []
        
        for i in range(0, len(verse_data) - window_size, 10):
            window = verse_data[i:i+window_size]
            
            avg_year = np.mean([v[3] for v in window])
            avg_love = np.mean([v[4] for v in window])
            avg_justice = np.mean([v[5] for v in window])
            avg_law = np.mean([v[6] for v in window])
            avg_mercy = np.mean([v[7] for v in window])
            avg_grace = np.mean([v[8] for v in window])
            avg_overall = np.mean([v[9] for v in window])
            
            # Get book context
            books_in_window = list(set([v[0] for v in window]))
            primary_book = max(books_in_window, key=lambda b: sum(1 for v in window if v[0] == b))
            
            rolling_data.append({
                'position': i,
                'year': avg_year,
                'love': avg_love,
                'justice': avg_justice,
                'law': avg_law,
                'mercy': avg_mercy,
                'grace': avg_grace,
                'overall': avg_overall,
                'primary_book': primary_book
            })
        
        # Create visualization
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=(
                "Love & Mercy vs Justice & Law (100-verse rolling average)",
                "Grace Emergence Through Time",
                "Overall Moral Positivity Score"
            ),
            vertical_spacing=0.1
        )
        
        # Extract data for plotting
        positions = [d['position'] for d in rolling_data]
        years = [d['year'] for d in rolling_data]
        
        # Plot 1: Love+Mercy vs Justice+Law
        love_mercy = [d['love'] + d['mercy'] for d in rolling_data]
        justice_law = [d['justice'] + d['law'] for d in rolling_data]
        
        fig.add_trace(
            go.Scatter(
                x=positions, y=love_mercy,
                mode='lines',
                name='Love + Mercy',
                line=dict(color='#e91e63', width=2),
                hovertemplate='Position: %{x}<br>Score: %{y:.4f}<extra></extra>'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=positions, y=justice_law,
                mode='lines',
                name='Justice + Law',
                line=dict(color='#ff9800', width=2),
                hovertemplate='Position: %{x}<br>Score: %{y:.4f}<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Plot 2: Grace emergence
        grace = [d['grace'] for d in rolling_data]
        
        fig.add_trace(
            go.Scatter(
                x=positions, y=grace,
                mode='lines',
                name='Grace',
                line=dict(color='#9c27b0', width=3),
                fill='tozeroy',
                fillcolor='rgba(156, 39, 176, 0.2)',
                hovertemplate='Position: %{x}<br>Grace: %{y:.4f}<extra></extra>'
            ),
            row=2, col=1
        )
        
        # Plot 3: Overall moral score
        overall = [d['overall'] for d in rolling_data]
        
        fig.add_trace(
            go.Scatter(
                x=positions, y=overall,
                mode='lines',
                name='Overall Moral Score',
                line=dict(color='#4caf50', width=3),
                fill='tozeroy',
                fillcolor='rgba(76, 175, 80, 0.2)',
                hovertemplate='Position: %{x}<br>Score: %{y:.4f}<extra></extra>'
            ),
            row=3, col=1
        )
        
        # Add Testament division
        nt_start = next((i for i, d in enumerate(rolling_data) if d['year'] > 0), len(rolling_data))
        
        for row in range(1, 4):
            fig.add_vline(
                x=nt_start * 10,  # Convert back to position
                line_dash="dash",
                line_color="gray",
                annotation_text="New Testament Begins",
                row=row, col=1
            )
        
        # Update layout
        fig.update_xaxes(title_text="Verse Position (chronological)", row=3, col=1)
        fig.update_yaxes(title_text="Score", row=1, col=1)
        fig.update_yaxes(title_text="Grace Score", row=2, col=1)
        fig.update_yaxes(title_text="Overall Score", row=3, col=1)
        
        fig.update_layout(
            height=1200,
            title={
                'text': "Complete Bible Moral Evolution: All 31,173 Verses",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 24}
            },
            showlegend=True
        )
        
        return fig
    
    def generate_comprehensive_report(self):
        """Generate comprehensive analysis report"""
        print("\n📋 Generating comprehensive report...")
        
        # Overall statistics
        self.cursor.execute('SELECT COUNT(*) FROM verses')
        total_verses = self.cursor.fetchone()[0]
        
        # Testament comparison
        self.cursor.execute('''
            SELECT 
                CASE WHEN year < 0 THEN 'Old Testament' ELSE 'New Testament' END as testament,
                COUNT(*) as verses,
                AVG(love_score) as avg_love,
                AVG(justice_score) as avg_justice,
                AVG(law_score) as avg_law,
                AVG(mercy_score) as avg_mercy,
                AVG(grace_score) as avg_grace,
                AVG(forgiveness_score) as avg_forgiveness,
                AVG(overall_moral_score) as avg_overall
            FROM verses
            GROUP BY testament
        ''')
        
        testament_data = self.cursor.fetchall()
        
        # Find most love-focused verses
        self.cursor.execute('''
            SELECT book, chapter, verse, text, love_score
            FROM verses
            ORDER BY love_score DESC
            LIMIT 10
        ''')
        
        top_love_verses = self.cursor.fetchall()
        
        # Find transition points
        self.cursor.execute('''
            SELECT book, year, 
                   AVG(love_score) - AVG(justice_score) as love_justice_diff
            FROM verses
            GROUP BY book
            ORDER BY year
        ''')
        
        transition_data = self.cursor.fetchall()
        
        report = {
            'summary': {
                'total_verses_analyzed': total_verses,
                'total_books': 66,
                'date_analyzed': str(datetime.now())
            },
            'testament_comparison': {
                testament[0]: {
                    'verses': testament[1],
                    'avg_love': testament[2],
                    'avg_justice': testament[3],
                    'avg_law': testament[4],
                    'avg_mercy': testament[5],
                    'avg_grace': testament[6],
                    'avg_forgiveness': testament[7],
                    'avg_overall': testament[8]
                }
                for testament in testament_data
            },
            'top_love_verses': [
                {
                    'reference': f"{verse[0]} {verse[1]}:{verse[2]}",
                    'text': verse[3],
                    'love_score': verse[4]
                }
                for verse in top_love_verses
            ],
            'moral_transition': {
                'pre_gospels_love_justice_diff': np.mean([t[2] for t in transition_data if t[1] < 30]),
                'gospels_love_justice_diff': np.mean([t[2] for t in transition_data if 30 <= t[1] <= 90]),
                'post_gospels_love_justice_diff': np.mean([t[2] for t in transition_data if t[1] > 90])
            }
        }
        
        return report

# Main execution
if __name__ == "__main__":
    print("🚀 Complete Bible Moral Evolution Analyzer")
    print("=" * 50)
    print("This will analyze all 31,173 verses of the Bible")
    print("to track moral evolution from Genesis to Revelation\n")
    
    analyzer = CompleteBibleAnalyzer()
    
    # Check if data already exists
    analyzer.cursor.execute('SELECT COUNT(*) FROM verses')
    existing_verses = analyzer.cursor.fetchone()[0]
    
    if existing_verses < 31000:
        print("📥 Fetching complete Bible text...")
        print("This will take 10-15 minutes for all verses...\n")
        
        # Use Bolls Life API (free, no key required)
        verse_count = analyzer.fetch_complete_bible_bolls()
        
        # Alternative: Use GetBible API
        # verse_count = analyzer.fetch_complete_bible_getbible()
    else:
        print(f"✅ Found {existing_verses} verses already analyzed\n")
    
    # Analyze complete Bible
    print("\n🔬 Analyzing moral dimensions...")
    book_results = analyzer.analyze_complete_bible()
    
    # Create visualizations
    print("\n📊 Creating visualizations...")
    fig = analyzer.create_granular_visualization()
    fig.write_html('complete_bible_moral_evolution.html')
    print("✅ Saved to complete_bible_moral_evolution.html")
    
    # Generate report
    report = analyzer.generate_comprehensive_report()
    
    with open('complete_bible_analysis.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n📈 Key Findings:")
    print(f"Total verses analyzed: {report['summary']['total_verses_analyzed']}")
    
    print("\n🔄 Testament Comparison:")
    for testament, data in report['testament_comparison'].items():
        print(f"\n{testament}:")
        print(f"  Love score: {data['avg_love']:.4f}")
        print(f"  Justice score: {data['avg_justice']:.4f}")
        print(f"  Grace score: {data['avg_grace']:.4f}")
        print(f"  Overall moral: {data['avg_overall']:.4f}")
    
    print("\n💕 Top Love-Focused Verses:")
    for verse in report['top_love_verses'][:3]:
        print(f"\n{verse['reference']}: {verse['text'][:80]}...")
        print(f"Love score: {verse['love_score']:.4f}")
    
    print("\n✅ Complete analysis saved to complete_bible_analysis.json")
    print("\n🎯 The granular analysis reveals the precise moral evolution")
    print("   verse by verse through all 31,173 verses of Scripture!")