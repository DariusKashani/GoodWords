"""
Bible Moral Evolution Analyzer
Track how moral dimensions shift across biblical history
"""

import requests
import json
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple
from dataclasses import dataclass
import plotly.graph_objects as go
from plotly.subplots import make_subplots
# from sentence_transformers import SentenceTransformer  # Optional for advanced similarity
import re

@dataclass 
class BiblicalPeriod:
    name: str
    books: List[str]
    approximate_date: int  # Years BCE/CE
    description: str

# Biblical chronology (approximate dates)
BIBLICAL_TIMELINE = [
    BiblicalPeriod("Torah/Law", ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy"], -1400, "Mosaic Law foundation"),
    BiblicalPeriod("Early History", ["Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel"], -1200, "Conquest and early monarchy"),
    BiblicalPeriod("Monarchy", ["1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles"], -900, "United and divided kingdom"),
    BiblicalPeriod("Wisdom Literature", ["Job", "Psalms", "Proverbs", "Ecclesiastes", "Song of Solomon"], -600, "Poetic and wisdom writings"),
    BiblicalPeriod("Major Prophets", ["Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel"], -700, "Prophetic warnings and hope"),
    BiblicalPeriod("Post-Exilic", ["Ezra", "Nehemiah", "Esther"], -450, "Return from exile"),
    BiblicalPeriod("Minor Prophets", ["Hosea", "Joel", "Amos", "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi"], -750, "Twelve prophets"),
    BiblicalPeriod("Gospels", ["Matthew", "Mark", "Luke", "John"], 30, "Life and teachings of Jesus"),
    BiblicalPeriod("Early Church", ["Acts"], 50, "Formation of the church"),
    BiblicalPeriod("Pauline Epistles", ["Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians", "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon"], 55, "Paul's teachings"),
    BiblicalPeriod("General Epistles", ["Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude"], 65, "General letters"),
    BiblicalPeriod("Apocalyptic", ["Revelation"], 95, "Prophetic vision")
]

class BibleMoralEvolution:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.moral_dimensions = {
            'justice_law': ['justice', 'judgment', 'law', 'commandment', 'righteous', 'punish', 'avenge'],
            'love_mercy': ['love', 'mercy', 'compassion', 'forgive', 'grace', 'kindness', 'gentle'],
            'obedience_faith': ['obey', 'faith', 'trust', 'believe', 'follow', 'submit', 'serve'],
            'holiness_purity': ['holy', 'pure', 'clean', 'sanctify', 'consecrate', 'separate', 'defile'],
            'wisdom_knowledge': ['wisdom', 'understand', 'knowledge', 'teach', 'learn', 'discern', 'truth'],
            'humility_pride': ['humble', 'meek', 'lowly', 'proud', 'boast', 'exalt', 'arrogant'],
            'peace_violence': ['peace', 'war', 'sword', 'battle', 'destroy', 'kill', 'heal'],
            'wealth_poverty': ['rich', 'poor', 'money', 'treasure', 'possess', 'give', 'share']
        }
        self.timeline_data = []
        
    def fetch_bible_text(self, translation: str = "ESV"):
        """Fetch Bible text from API"""
        # Using API.Bible (requires registration at https://scripture.api.bible/)
        # Alternative: Use local Bible JSON files or web scraping
        
        # For demo, using sample verses from each period
        sample_verses = {
            "Torah/Law": [
                {"reference": "Exodus 20:13", "text": "You shall not murder."},
                {"reference": "Leviticus 19:18", "text": "You shall love your neighbor as yourself."},
                {"reference": "Deuteronomy 6:5", "text": "You shall love the Lord your God with all your heart and with all your soul and with all your might."}
            ],
            "Wisdom Literature": [
                {"reference": "Proverbs 3:5", "text": "Trust in the Lord with all your heart, and do not lean on your own understanding."},
                {"reference": "Psalm 23:1", "text": "The Lord is my shepherd; I shall not want."}
            ],
            "Major Prophets": [
                {"reference": "Isaiah 1:17", "text": "Learn to do good; seek justice, correct oppression; bring justice to the fatherless, plead the widow's cause."},
                {"reference": "Micah 6:8", "text": "He has told you, O man, what is good; and what does the Lord require of you but to do justice, and to love kindness, and to walk humbly with your God?"}
            ],
            "Gospels": [
                {"reference": "Matthew 5:44", "text": "But I say to you, Love your enemies and pray for those who persecute you"},
                {"reference": "Matthew 22:39", "text": "You shall love your neighbor as yourself."},
                {"reference": "John 13:34", "text": "A new commandment I give to you, that you love one another: just as I have loved you, you also are to love one another."}
            ],
            "Pauline Epistles": [
                {"reference": "Romans 12:21", "text": "Do not be overcome by evil, but overcome evil with good."},
                {"reference": "1 Corinthians 13:13", "text": "So now faith, hope, and love abide, these three; but the greatest of these is love."},
                {"reference": "Galatians 5:22", "text": "But the fruit of the Spirit is love, joy, peace, patience, kindness, goodness, faithfulness"}
            ]
        }
        
        return sample_verses
    
    def analyze_moral_dimensions(self, text: str) -> Dict[str, float]:
        """Analyze text for moral dimension scores"""
        scores = {}
        text_lower = text.lower()
        
        for dimension, keywords in self.moral_dimensions.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            scores[dimension] = score / len(keywords) if keywords else 0
            
        return scores
    
    def create_moral_evolution_timeline(self):
        """Create timeline showing moral dimension evolution"""
        
        # Analyze each period
        period_analyses = []
        
        for period in BIBLICAL_TIMELINE:
            period_scores = {dim: [] for dim in self.moral_dimensions}
            
            # Get verses for this period (in real implementation, fetch all verses)
            verses = self.fetch_bible_text().get(period.name, [])
            
            for verse in verses:
                scores = self.analyze_moral_dimensions(verse['text'])
                for dim, score in scores.items():
                    period_scores[dim].append(score)
            
            # Average scores for period
            avg_scores = {dim: np.mean(scores) if scores else 0 
                         for dim, scores in period_scores.items()}
            
            period_analyses.append({
                'period': period.name,
                'date': period.approximate_date,
                'scores': avg_scores
            })
        
        return period_analyses
    
    def visualize_moral_arch(self, timeline_data):
        """Create visualization of moral evolution across biblical timeline"""
        
        # Extract data for plotting
        dates = [p['date'] for p in timeline_data]
        periods = [p['period'] for p in timeline_data]
        
        # Create figure with subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=("Moral Dimensions Across Biblical Timeline", 
                           "Love/Mercy vs Justice/Law Balance"),
            vertical_spacing=0.15,
            row_heights=[0.7, 0.3]
        )
        
        # Plot each moral dimension
        colors = ['red', 'blue', 'green', 'purple', 'orange', 'brown', 'pink', 'gray']
        
        for i, (dimension, color) in enumerate(zip(self.moral_dimensions.keys(), colors)):
            y_values = [p['scores'][dimension] for p in timeline_data]
            
            fig.add_trace(
                go.Scatter(
                    x=dates,
                    y=y_values,
                    mode='lines+markers',
                    name=dimension.replace('_', ' ').title(),
                    line=dict(color=color, width=2),
                    marker=dict(size=8),
                    hovertext=periods,
                    hovertemplate='%{hovertext}<br>%{y:.3f}<extra></extra>'
                ),
                row=1, col=1
            )
        
        # Add special focus on Love/Mercy vs Justice/Law
        love_mercy = [p['scores']['love_mercy'] for p in timeline_data]
        justice_law = [p['scores']['justice_law'] for p in timeline_data]
        ratio = [l/(j+0.001) for l, j in zip(love_mercy, justice_law)]
        
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=ratio,
                mode='lines+markers',
                name='Love/Justice Ratio',
                line=dict(color='red', width=3),
                fill='tozeroy',
                hovertext=periods,
                hovertemplate='%{hovertext}<br>Ratio: %{y:.2f}<extra></extra>'
            ),
            row=2, col=1
        )
        
        # Add vertical line at 0 CE
        fig.add_vline(x=0, line_dash="dash", line_color="gray", 
                     annotation_text="BCE | CE", annotation_position="top")
        
        # Update layout
        fig.update_xaxes(title_text="Year (BCE/CE)", row=2, col=1)
        fig.update_yaxes(title_text="Dimension Score", row=1, col=1)
        fig.update_yaxes(title_text="Love/Justice", row=2, col=1)
        
        fig.update_layout(
            height=800,
            title_text="The Moral Arc of Biblical History",
            hovermode='x unified',
            showlegend=True
        )
        
        return fig
    
    def find_nearest_verses(self, user_belief: str, top_k: int = 5):
        """Find Bible verses nearest to user's stated belief"""
        
        # Simple keyword-based similarity for demo
        def calculate_similarity(text1: str, text2: str) -> float:
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            intersection = words1.intersection(words2)
            union = words1.union(words2)
            return len(intersection) / len(union) if union else 0
        
        # Sample verse database (in practice, would be comprehensive)
        verse_database = [
            {"ref": "Matthew 5:44", "text": "Love your enemies and pray for those who persecute you"},
            {"ref": "Romans 12:21", "text": "Do not be overcome by evil, but overcome evil with good"},
            {"ref": "Proverbs 3:5", "text": "Trust in the Lord with all your heart"},
            {"ref": "1 Corinthians 13:4", "text": "Love is patient and kind; love does not envy or boast"},
            {"ref": "Micah 6:8", "text": "Do justice, love kindness, walk humbly with your God"},
            {"ref": "Galatians 5:22", "text": "The fruit of the Spirit is love, joy, peace, patience, kindness"},
            {"ref": "James 1:27", "text": "Pure religion is to visit orphans and widows in their affliction"},
            {"ref": "Matthew 25:40", "text": "Whatever you did for the least of these, you did for me"}
        ]
        
        # Calculate similarities
        similarities = []
        for verse in verse_database:
            similarity = calculate_similarity(user_belief, verse['text'])
            similarities.append({
                'verse': verse,
                'similarity': similarity,
                'moral_dims': self.analyze_moral_dimensions(verse['text'])
            })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        
        return similarities[:top_k]

def create_interactive_belief_matcher():
    """Create interactive tool for matching user beliefs to Bible verses"""
    
    html_content = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Biblical Belief Matcher</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%);
            }
            .input-section {
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }
            textarea {
                width: 100%;
                height: 100px;
                padding: 10px;
                font-size: 16px;
                border: 2px solid #ddd;
                border-radius: 5px;
            }
            button {
                background: #4CAF50;
                color: white;
                padding: 12px 30px;
                font-size: 16px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                margin-top: 10px;
            }
            button:hover {
                background: #45a049;
            }
            .results {
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
            .verse-card {
                background: #f9f9f9;
                padding: 15px;
                margin: 10px 0;
                border-left: 4px solid #4CAF50;
                border-radius: 5px;
            }
            .verse-ref {
                font-weight: bold;
                color: #2c5aa0;
            }
            .verse-text {
                font-style: italic;
                margin: 10px 0;
            }
            .similarity-score {
                color: #666;
                font-size: 14px;
            }
            .moral-dims {
                display: flex;
                gap: 10px;
                flex-wrap: wrap;
                margin-top: 10px;
            }
            .dim-tag {
                background: #e3f2fd;
                padding: 3px 8px;
                border-radius: 15px;
                font-size: 12px;
            }
        </style>
    </head>
    <body>
        <h1>🕊️ Biblical Belief Matcher</h1>
        <p>Enter your belief or moral principle to find related Bible verses:</p>
        
        <div class="input-section">
            <textarea id="beliefInput" placeholder="Example: I believe in helping those who cannot help themselves..."></textarea>
            <button onclick="findVerses()">Find Related Verses</button>
        </div>
        
        <div id="results" class="results" style="display:none;">
            <h2>Related Bible Verses</h2>
            <div id="verseList"></div>
        </div>
        
        <script>
            // Sample verse database with pre-calculated embeddings (simplified)
            const verses = [
                {
                    ref: "Matthew 25:40", 
                    text: "Whatever you did for the least of these brothers and sisters of mine, you did for me",
                    themes: ["compassion", "service", "love"]
                },
                {
                    ref: "James 1:27",
                    text: "Pure and undefiled religion is this: to visit orphans and widows in their affliction",
                    themes: ["compassion", "service", "purity"]
                },
                {
                    ref: "Proverbs 31:8-9",
                    text: "Speak up for those who cannot speak for themselves, for the rights of all who are destitute",
                    themes: ["justice", "advocacy", "compassion"]
                },
                {
                    ref: "Isaiah 1:17",
                    text: "Learn to do right; seek justice. Defend the oppressed. Take up the cause of the fatherless",
                    themes: ["justice", "learning", "advocacy"]
                },
                {
                    ref: "Micah 6:8",
                    text: "What does the Lord require of you? To act justly and to love mercy and to walk humbly",
                    themes: ["justice", "mercy", "humility"]
                }
            ];
            
            function calculateSimilarity(text1, text2) {
                // Simplified similarity calculation
                const words1 = text1.toLowerCase().split(/\s+/);
                const words2 = text2.toLowerCase().split(/\s+/);
                
                const commonWords = words1.filter(word => words2.includes(word));
                return commonWords.length / Math.max(words1.length, words2.length);
            }
            
            function findVerses() {
                const userBelief = document.getElementById('beliefInput').value;
                if (!userBelief.trim()) {
                    alert('Please enter a belief or moral principle');
                    return;
                }
                
                // Calculate similarities
                const results = verses.map(verse => ({
                    ...verse,
                    similarity: calculateSimilarity(userBelief, verse.text)
                })).sort((a, b) => b.similarity - a.similarity);
                
                // Display results
                const resultsDiv = document.getElementById('results');
                const verseListDiv = document.getElementById('verseList');
                
                verseListDiv.innerHTML = results.slice(0, 5).map(result => `
                    <div class="verse-card">
                        <div class="verse-ref">${result.ref}</div>
                        <div class="verse-text">"${result.text}"</div>
                        <div class="similarity-score">Similarity: ${(result.similarity * 100).toFixed(0)}%</div>
                        <div class="moral-dims">
                            ${result.themes.map(theme => 
                                `<span class="dim-tag">${theme}</span>`
                            ).join('')}
                        </div>
                    </div>
                `).join('');
                
                resultsDiv.style.display = 'block';
            }
        </script>
    </body>
    </html>
    '''
    
    with open('/Users/dariuskashani/CodeProjects/GoodWords/belief_matcher.html', 'w') as f:
        f.write(html_content)
    
    return html_content

# Main execution
if __name__ == "__main__":
    print("📖 Bible Moral Evolution Analyzer")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = BibleMoralEvolution()
    
    # Create timeline analysis
    print("\n📊 Analyzing moral dimensions across biblical timeline...")
    timeline_data = analyzer.create_moral_evolution_timeline()
    
    # Print summary
    print("\nMoral Evolution Summary:")
    print(f"{'Period':<20} {'Date':<8} {'Love/Mercy':<12} {'Justice/Law':<12}")
    print("-" * 60)
    
    for period in timeline_data:
        love_score = period['scores'].get('love_mercy', 0)
        justice_score = period['scores'].get('justice_law', 0)
        print(f"{period['period']:<20} {period['date']:<8} {love_score:<12.3f} {justice_score:<12.3f}")
    
    # Test belief matcher
    print("\n🔍 Testing Belief Matcher...")
    user_belief = "I believe we should help those who cannot help themselves"
    matches = analyzer.find_nearest_verses(user_belief, top_k=3)
    
    print(f"\nFor belief: '{user_belief}'")
    print("Nearest verses:")
    for match in matches:
        print(f"\n- {match['verse']['ref']}: \"{match['verse']['text']}\"")
        print(f"  Similarity: {match['similarity']:.2%}")
    
    # Create visualization
    fig = analyzer.visualize_moral_arch(timeline_data)
    fig.write_html('/Users/dariuskashani/CodeProjects/GoodWords/bible_moral_evolution.html')
    print("\n✅ Visualization saved to bible_moral_evolution.html")
    
    # Create belief matcher interface
    create_interactive_belief_matcher()
    print("✅ Belief matcher interface saved to belief_matcher.html")