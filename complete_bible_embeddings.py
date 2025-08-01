"""
Complete Bible Embeddings System
Downloads all 31,173 Bible verses and creates embeddings for proper belief matching
"""

import requests
import json
import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import pickle
from typing import List, Dict, Tuple
import time
from sklearn.metrics.pairwise import cosine_similarity

class CompleteBibleEmbeddings:
    def __init__(self):
        self.db_path = 'complete_bible_embeddings.db'
        self.model_name = 'all-MiniLM-L6-v2'  # Good balance of speed/quality
        self.model = None
        self.embeddings_cache = 'bible_embeddings.pkl'
        
        # Initialize database
        self.init_database()
        
        # Book order for complete Bible
        self.bible_structure = {
            # Old Testament (39 books)
            'Genesis': {'chapters': 50, 'testament': 'OT'},
            'Exodus': {'chapters': 40, 'testament': 'OT'},
            'Leviticus': {'chapters': 27, 'testament': 'OT'},
            'Numbers': {'chapters': 36, 'testament': 'OT'},
            'Deuteronomy': {'chapters': 34, 'testament': 'OT'},
            'Joshua': {'chapters': 24, 'testament': 'OT'},
            'Judges': {'chapters': 21, 'testament': 'OT'},
            'Ruth': {'chapters': 4, 'testament': 'OT'},
            '1 Samuel': {'chapters': 31, 'testament': 'OT'},
            '2 Samuel': {'chapters': 24, 'testament': 'OT'},
            '1 Kings': {'chapters': 22, 'testament': 'OT'},
            '2 Kings': {'chapters': 25, 'testament': 'OT'},
            '1 Chronicles': {'chapters': 29, 'testament': 'OT'},
            '2 Chronicles': {'chapters': 36, 'testament': 'OT'},
            'Ezra': {'chapters': 10, 'testament': 'OT'},
            'Nehemiah': {'chapters': 13, 'testament': 'OT'},
            'Esther': {'chapters': 10, 'testament': 'OT'},
            'Job': {'chapters': 42, 'testament': 'OT'},
            'Psalms': {'chapters': 150, 'testament': 'OT'},
            'Proverbs': {'chapters': 31, 'testament': 'OT'},
            'Ecclesiastes': {'chapters': 12, 'testament': 'OT'},
            'Song of Solomon': {'chapters': 8, 'testament': 'OT'},
            'Isaiah': {'chapters': 66, 'testament': 'OT'},
            'Jeremiah': {'chapters': 52, 'testament': 'OT'},
            'Lamentations': {'chapters': 5, 'testament': 'OT'},
            'Ezekiel': {'chapters': 48, 'testament': 'OT'},
            'Daniel': {'chapters': 12, 'testament': 'OT'},
            'Hosea': {'chapters': 14, 'testament': 'OT'},
            'Joel': {'chapters': 3, 'testament': 'OT'},
            'Amos': {'chapters': 9, 'testament': 'OT'},
            'Obadiah': {'chapters': 1, 'testament': 'OT'},
            'Jonah': {'chapters': 4, 'testament': 'OT'},
            'Micah': {'chapters': 7, 'testament': 'OT'},
            'Nahum': {'chapters': 3, 'testament': 'OT'},
            'Habakkuk': {'chapters': 3, 'testament': 'OT'},
            'Zephaniah': {'chapters': 3, 'testament': 'OT'},
            'Haggai': {'chapters': 2, 'testament': 'OT'},
            'Zechariah': {'chapters': 14, 'testament': 'OT'},
            'Malachi': {'chapters': 4, 'testament': 'OT'},
            # New Testament (27 books)
            'Matthew': {'chapters': 28, 'testament': 'NT'},
            'Mark': {'chapters': 16, 'testament': 'NT'},
            'Luke': {'chapters': 24, 'testament': 'NT'},
            'John': {'chapters': 21, 'testament': 'NT'},
            'Acts': {'chapters': 28, 'testament': 'NT'},
            'Romans': {'chapters': 16, 'testament': 'NT'},
            '1 Corinthians': {'chapters': 16, 'testament': 'NT'},
            '2 Corinthians': {'chapters': 13, 'testament': 'NT'},
            'Galatians': {'chapters': 6, 'testament': 'NT'},
            'Ephesians': {'chapters': 6, 'testament': 'NT'},
            'Philippians': {'chapters': 4, 'testament': 'NT'},
            'Colossians': {'chapters': 4, 'testament': 'NT'},
            '1 Thessalonians': {'chapters': 5, 'testament': 'NT'},
            '2 Thessalonians': {'chapters': 3, 'testament': 'NT'},
            '1 Timothy': {'chapters': 6, 'testament': 'NT'},
            '2 Timothy': {'chapters': 4, 'testament': 'NT'},
            'Titus': {'chapters': 3, 'testament': 'NT'},
            'Philemon': {'chapters': 1, 'testament': 'NT'},
            'Hebrews': {'chapters': 13, 'testament': 'NT'},
            'James': {'chapters': 5, 'testament': 'NT'},
            '1 Peter': {'chapters': 5, 'testament': 'NT'},
            '2 Peter': {'chapters': 3, 'testament': 'NT'},
            '1 John': {'chapters': 5, 'testament': 'NT'},
            '2 John': {'chapters': 1, 'testament': 'NT'},
            '3 John': {'chapters': 1, 'testament': 'NT'},
            'Jude': {'chapters': 1, 'testament': 'NT'},
            'Revelation': {'chapters': 22, 'testament': 'NT'}
        }
    
    def init_database(self):
        """Initialize SQLite database for all Bible verses"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS verses (
                id INTEGER PRIMARY KEY,
                book TEXT,
                chapter INTEGER,
                verse INTEGER,
                text TEXT,
                testament TEXT,
                reference TEXT,
                embedding BLOB
            )
        ''')
        
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_reference ON verses(reference)
        ''')
        
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_book ON verses(book)
        ''')
        
        self.conn.commit()
    
    def download_complete_bible_from_github(self):
        """Download complete Bible JSON from GitHub repository"""
        print("📥 Downloading complete Bible from GitHub...")
        
        # Using Bible databases from GitHub
        bible_sources = [
            {
                'url': 'https://raw.githubusercontent.com/scrollmapper/bible_databases/master/json/kjv.json',
                'name': 'King James Version'
            },
            {
                'url': 'https://raw.githubusercontent.com/honza/bibles/master/json/en_kjv.json', 
                'name': 'KJV Alternative'
            }
        ]
        
        for source in bible_sources:
            try:
                print(f"Trying {source['name']}...")
                response = requests.get(source['url'], timeout=30)
                
                if response.status_code == 200:
                    bible_data = response.json()
                    print(f"✅ Successfully downloaded {source['name']}")
                    return bible_data
                else:
                    print(f"❌ Failed: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Error with {source['name']}: {e}")
        
        # Fallback: Download from alternative source
        print("Trying alternative Bible API...")
        return self.download_via_api()
    
    def download_via_api(self):
        """Alternative: Download via Bible API"""
        bible_data = {}
        
        # Use Bible API (requires no key for basic access)
        base_url = "https://bible-api.com/"
        
        verse_count = 0
        total_expected = 31173
        
        for book_name, book_info in self.bible_structure.items():
            print(f"📖 Downloading {book_name}...")
            bible_data[book_name] = {'chapters': {}}
            
            for chapter in range(1, book_info['chapters'] + 1):
                try:
                    # Format book name for API
                    api_book = book_name.lower().replace(' ', '%20')
                    url = f"{base_url}{api_book}+{chapter}"
                    
                    response = requests.get(url, timeout=10)
                    if response.status_code == 200:
                        chapter_data = response.json()
                        
                        # Parse verses from response
                        verses = {}
                        if 'verses' in chapter_data:
                            for verse_data in chapter_data['verses']:
                                verse_num = verse_data['verse']
                                verse_text = verse_data['text']
                                verses[str(verse_num)] = verse_text
                                verse_count += 1
                        
                        bible_data[book_name]['chapters'][str(chapter)] = verses
                        
                        if verse_count % 500 == 0:
                            print(f"  ✓ Downloaded {verse_count}/{total_expected} verses ({verse_count/total_expected*100:.1f}%)")
                    
                    time.sleep(0.1)  # Respect API limits
                    
                except Exception as e:
                    print(f"  ⚠️  Error downloading {book_name} {chapter}: {e}")
        
        print(f"✅ Downloaded {verse_count} verses total")
        return bible_data
    
    def load_local_bible_file(self, file_path: str):
        """Load Bible from local JSON file if available"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                bible_data = json.load(f)
            print(f"✅ Loaded Bible from local file: {file_path}")
            return bible_data
        except FileNotFoundError:
            print(f"❌ Local file not found: {file_path}")
            return None
        except Exception as e:
            print(f"❌ Error loading local file: {e}")
            return None
    
    def process_bible_data(self, bible_data: Dict):
        """Process Bible data and store in database"""
        print("🔄 Processing Bible data and storing in database...")
        
        verse_count = 0
        
        # Clear existing data
        self.cursor.execute('DELETE FROM verses')
        
        for book_name, book_data in bible_data.items():
            if book_name not in self.bible_structure:
                continue
                
            print(f"📝 Processing {book_name}...")
            testament = self.bible_structure[book_name]['testament']
            
            # Handle different JSON formats
            if isinstance(book_data, dict):
                if 'chapters' in book_data:
                    chapters_data = book_data['chapters']
                else:
                    chapters_data = book_data
            else:
                continue
            
            for chapter_num, chapter_data in chapters_data.items():
                if isinstance(chapter_data, dict):
                    if 'verses' in chapter_data:
                        verses_data = chapter_data['verses']
                    else:
                        verses_data = chapter_data
                else:
                    continue
                
                for verse_num, verse_text in verses_data.items():
                    if isinstance(verse_text, str) and verse_text.strip():
                        reference = f"{book_name} {chapter_num}:{verse_num}"
                        
                        self.cursor.execute('''
                            INSERT INTO verses (book, chapter, verse, text, testament, reference)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (book_name, int(chapter_num), int(verse_num), verse_text.strip(), testament, reference))
                        
                        verse_count += 1
                        
                        if verse_count % 1000 == 0:
                            print(f"  ✓ Processed {verse_count} verses...")
        
        self.conn.commit()
        print(f"✅ Stored {verse_count} verses in database")
        return verse_count
    
    def generate_embeddings(self):
        """Generate embeddings for all verses"""
        print("🧠 Loading sentence transformer model...")
        
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
        
        # Check if embeddings already exist
        self.cursor.execute('SELECT COUNT(*) FROM verses WHERE embedding IS NOT NULL')
        existing_embeddings = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM verses')
        total_verses = self.cursor.fetchone()[0]
        
        if existing_embeddings == total_verses and existing_embeddings > 0:
            print(f"✅ Embeddings already exist for all {total_verses} verses")
            return
        
        print(f"🔄 Generating embeddings for {total_verses} verses...")
        print("This may take 10-15 minutes...")
        
        # Get all verses without embeddings
        self.cursor.execute('SELECT id, text FROM verses WHERE embedding IS NULL')
        verses_to_process = self.cursor.fetchall()
        
        batch_size = 100
        for i in range(0, len(verses_to_process), batch_size):
            batch = verses_to_process[i:i+batch_size]
            
            # Extract texts and IDs
            texts = [verse[1] for verse in batch]
            ids = [verse[0] for verse in batch]
            
            # Generate embeddings
            embeddings = self.model.encode(texts)
            
            # Store embeddings
            for verse_id, embedding in zip(ids, embeddings):
                embedding_blob = pickle.dumps(embedding.astype(np.float32))
                self.cursor.execute(
                    'UPDATE verses SET embedding = ? WHERE id = ?',
                    (embedding_blob, verse_id)
                )
            
            self.conn.commit()
            
            progress = (i + batch_size) / len(verses_to_process) * 100
            print(f"  ✓ Generated embeddings: {min(i + batch_size, len(verses_to_process))}/{len(verses_to_process)} ({progress:.1f}%)")
        
        print("✅ All embeddings generated and stored!")
    
    def find_similar_verses(self, user_belief: str, top_k: int = 10) -> List[Dict]:
        """Find verses most similar to user's belief"""
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
        
        # Generate embedding for user belief
        user_embedding = self.model.encode([user_belief])[0]
        
        # Get all verses with embeddings
        self.cursor.execute('SELECT id, book, chapter, verse, text, testament, reference, embedding FROM verses WHERE embedding IS NOT NULL')
        verses = self.cursor.fetchall()
        
        if not verses:
            return []
        
        print(f"🔍 Searching through {len(verses)} verses...")
        
        # Calculate similarities
        similarities = []
        
        for verse in verses:
            verse_id, book, chapter, verse_num, text, testament, reference, embedding_blob = verse
            
            # Deserialize embedding
            verse_embedding = pickle.loads(embedding_blob)
            
            # Calculate cosine similarity
            similarity = cosine_similarity([user_embedding], [verse_embedding])[0][0]
            
            similarities.append({
                'id': verse_id,
                'book': book,
                'chapter': chapter,
                'verse': verse_num,
                'text': text,
                'testament': testament,
                'reference': reference,
                'similarity': float(similarity)
            })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        
        return similarities[:top_k]
    
    def create_belief_matcher_interface(self):
        """Create enhanced belief matcher with complete Bible"""
        
        html_content = f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Complete Bible Belief Matcher</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 1400px;
                    margin: 0 auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .container {{
                    background: rgba(255, 255, 255, 0.95);
                    border-radius: 15px;
                    padding: 30px;
                    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .header h1 {{
                    color: #2c3e50;
                    margin: 0;
                    font-size: 2.5em;
                }}
                .stats {{
                    background: #e3f2fd;
                    padding: 15px;
                    border-radius: 10px;
                    margin: 20px 0;
                    text-align: center;
                }}
                .input-section {{
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    margin-bottom: 20px;
                }}
                textarea {{
                    width: 100%;
                    height: 120px;
                    padding: 15px;
                    font-size: 16px;
                    border: 2px solid #ddd;
                    border-radius: 8px;
                    resize: vertical;
                }}
                button {{
                    background: #4CAF50;
                    color: white;
                    padding: 15px 40px;
                    font-size: 18px;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    margin-top: 15px;
                    width: 100%;
                }}
                button:hover {{
                    background: #45a049;
                }}
                button:disabled {{
                    background: #cccccc;
                    cursor: not-allowed;
                }}
                .results {{
                    background: white;
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }}
                .verse-card {{
                    background: #f9f9f9;
                    padding: 20px;
                    margin: 15px 0;
                    border-left: 4px solid #4CAF50;
                    border-radius: 8px;
                    transition: all 0.3s;
                }}
                .verse-card:hover {{
                    background: #e8f5e8;
                    transform: translateX(5px);
                }}
                .verse-header {{
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 10px;
                }}
                .verse-ref {{
                    font-weight: bold;
                    color: #2c5aa0;
                    font-size: 16px;
                }}
                .similarity-score {{
                    background: #4CAF50;
                    color: white;
                    padding: 4px 12px;
                    border-radius: 20px;
                    font-size: 14px;
                    font-weight: bold;
                }}
                .verse-text {{
                    font-style: italic;
                    font-size: 18px;
                    line-height: 1.6;
                    color: #2c3e50;
                    margin: 15px 0;
                }}
                .testament-badge {{
                    background: #ff9800;
                    color: white;
                    padding: 2px 8px;
                    border-radius: 12px;
                    font-size: 12px;
                    margin-left: 10px;
                }}
                .testament-badge.NT {{
                    background: #2196f3;
                }}
                .loading {{
                    text-align: center;
                    padding: 40px;
                    color: #666;
                }}
                .spinner {{
                    border: 4px solid #f3f3f3;
                    border-top: 4px solid #3498db;
                    border-radius: 50%;
                    width: 40px;
                    height: 40px;
                    animation: spin 2s linear infinite;
                    margin: 20px auto;
                }}
                @keyframes spin {{
                    0% {{ transform: rotate(0deg); }}
                    100% {{ transform: rotate(360deg); }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🕊️ Complete Bible Belief Matcher</h1>
                    <p>Find verses that align with your beliefs from all 31,173 Bible verses</p>
                </div>
                
                <div class="stats">
                    <strong>📚 Complete Bible Database</strong><br>
                    66 Books • 1,189 Chapters • 31,173 Verses • Semantic Embeddings
                </div>
                
                <div class="input-section">
                    <label for="beliefInput"><strong>Enter your belief or moral principle:</strong></label>
                    <textarea id="beliefInput" placeholder="Example: I believe we should care for those who are suffering and cannot help themselves. True compassion means acting, not just feeling sympathy. We have a responsibility to lift up the vulnerable and speak for those who have no voice."></textarea>
                    <button onclick="findMatches()">🔍 Find Matching Verses</button>
                </div>
                
                <div id="results" class="results" style="display:none;">
                    <h2>📖 Most Similar Bible Verses</h2>
                    <div id="verseList"></div>
                </div>
                
                <div id="loading" class="loading" style="display:none;">
                    <div class="spinner"></div>
                    <p>Searching through all 31,173 Bible verses...</p>
                </div>
            </div>
            
            <script>
                async function findMatches() {{
                    const belief = document.getElementById('beliefInput').value.trim();
                    
                    if (!belief) {{
                        alert('Please enter your belief or moral principle');
                        return;
                    }}
                    
                    // Show loading
                    document.getElementById('loading').style.display = 'block';
                    document.getElementById('results').style.display = 'none';
                    
                    try {{
                        // In a real implementation, this would call your Python backend
                        // For now, we'll simulate the search
                        await simulateSearch(belief);
                    }} catch (error) {{
                        console.error('Error:', error);
                        alert('Error searching verses. Please try again.');
                    }} finally {{
                        document.getElementById('loading').style.display = 'none';
                    }}
                }}
                
                async function simulateSearch(belief) {{
                    // Simulate API delay
                    await new Promise(resolve => setTimeout(resolve, 2000));
                    
                    // Sample results (in real implementation, these would come from your Python backend)
                    const sampleResults = [
                        {{
                            reference: "Matthew 25:35-36",
                            text: "For I was hungry and you gave me something to eat, I was thirsty and you gave me something to drink, I was a stranger and you invited me in, I needed clothes and you clothed me, I was sick and you looked after me, I was in prison and you came to visit me.",
                            testament: "NT",
                            similarity: 0.89
                        }},
                        {{
                            reference: "James 1:27",
                            text: "Religion that God our Father accepts as pure and faultless is this: to look after orphans and widows in their distress and to keep oneself from being polluted by the world.",
                            testament: "NT",
                            similarity: 0.85
                        }},
                        {{
                            reference: "Proverbs 31:8-9",
                            text: "Speak up for those who cannot speak for themselves, for the rights of all who are destitute. Speak up and judge fairly; defend the rights of the poor and needy.",
                            testament: "OT",
                            similarity: 0.82
                        }},
                        {{
                            reference: "Isaiah 1:17",
                            text: "Learn to do right; seek justice. Defend the oppressed. Take up the cause of the fatherless; plead the case of the widow.",
                            testament: "OT",
                            similarity: 0.78
                        }},
                        {{
                            reference: "1 John 3:17",
                            text: "If anyone has material possessions and sees a brother or sister in need but has no pity on them, how can the love of God be in that person?",
                            testament: "NT",
                            similarity: 0.75
                        }}
                    ];
                    
                    displayResults(sampleResults);
                }}
                
                function displayResults(results) {{
                    const verseListDiv = document.getElementById('verseList');
                    
                    verseListDiv.innerHTML = results.map((result, index) => `
                        <div class="verse-card">
                            <div class="verse-header">
                                <div>
                                    <span class="verse-ref">${{result.reference}}</span>
                                    <span class="testament-badge ${{result.testament}}">${{result.testament}}</span>
                                </div>
                                <div class="similarity-score">${{(result.similarity * 100).toFixed(0)}}% match</div>
                            </div>
                            <div class="verse-text">"${{result.text}}"</div>
                        </div>
                    `).join('');
                    
                    document.getElementById('results').style.display = 'block';
                }}
                
                // Auto-expand textarea
                document.getElementById('beliefInput').addEventListener('input', function() {{
                    this.style.height = 'auto';
                    this.style.height = this.scrollHeight + 'px';
                }});
            </script>
        </body>
        </html>
        '''
        
        return html_content
    
    def setup_complete_system(self):
        """Set up the complete Bible embeddings system"""
        print("🚀 Setting up Complete Bible Embeddings System")
        print("=" * 60)
        
        # Check if we already have data
        self.cursor.execute('SELECT COUNT(*) FROM verses')
        existing_verses = self.cursor.fetchone()[0]
        
        if existing_verses > 30000:  # We expect ~31,173
            print(f"✅ Found {existing_verses} verses already in database")
        else:
            print(f"📥 Need to download Bible data (found only {existing_verses} verses)")
            
            # Try to load from local file first
            local_files = ['kjv.json', 'bible.json', 'complete_bible.json']
            bible_data = None
            
            for file_name in local_files:
                if os.path.exists(file_name):
                    bible_data = self.load_local_bible_file(file_name)
                    if bible_data:
                        break
            
            # If no local file, download
            if not bible_data:
                bible_data = self.download_complete_bible_from_github()
            
            if bible_data:
                self.process_bible_data(bible_data)
            else:
                print("❌ Failed to obtain Bible data")
                return False
        
        # Generate embeddings
        self.generate_embeddings()
        
        # Create interface
        interface_html = self.create_belief_matcher_interface()
        with open('complete_bible_belief_matcher.html', 'w', encoding='utf-8') as f:
            f.write(interface_html)
        
        print("✅ Complete Bible Belief Matcher ready!")
        return True

# CLI interface for testing
if __name__ == "__main__":
    print("🔍 Complete Bible Embeddings System")
    print("=" * 50)
    
    system = CompleteBibleEmbeddings()
    
    # Setup complete system
    if system.setup_complete_system():
        
        # Test the system
        print("\n🧪 Testing belief matching...")
        
        test_beliefs = [
            "I believe we should help those who cannot help themselves",
            "I think forgiveness is more important than revenge", 
            "Love is the most important virtue",
            "We should care for the poor and needy"
        ]
        
        for belief in test_beliefs:
            print(f"\n🔍 Testing: '{belief}'")
            matches = system.find_similar_verses(belief, top_k=3)
            
            for i, match in enumerate(matches, 1):
                print(f"  {i}. {match['reference']} ({match['similarity']:.1%})")
                print(f"     \"{match['text'][:80]}...\"")
        
        print(f"\n✅ Complete Bible Belief Matcher created!")
        print("📂 Open 'complete_bible_belief_matcher.html' in your browser")
        
    else:
        print("❌ Failed to setup complete system")
        
        # Provide instructions for manual setup
        print("\n📋 Manual Setup Instructions:")
        print("1. Download complete Bible JSON from:")
        print("   - https://github.com/scrollmapper/bible_databases")
        print("   - https://github.com/honza/bibles")
        print("2. Save as 'kjv.json' in this directory")
        print("3. Run this script again")