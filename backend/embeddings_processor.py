"""
Complete Bible Embeddings Processor
Generates embeddings for all 31,173 Bible verses
"""

import sqlite3
import json
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import time
from sklearn.metrics.pairwise import cosine_similarity

class BibleEmbeddingsProcessor:
    def __init__(self):
        self.data_dir = Path(__file__).parent / "data"
        self.embeddings_dir = Path(__file__).parent / "embeddings"
        self.embeddings_dir.mkdir(exist_ok=True)
        
        self.db_path = self.embeddings_dir / "bible_embeddings.db"
        self.model_name = 'all-MiniLM-L6-v2'  # Fast and accurate
        self.model = None
        
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for verses and embeddings"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS verses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book TEXT NOT NULL,
                chapter INTEGER NOT NULL,
                verse INTEGER NOT NULL,
                text TEXT NOT NULL,
                testament TEXT NOT NULL,
                reference TEXT NOT NULL UNIQUE,
                word_count INTEGER,
                embedding BLOB
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS moral_dimensions (
                verse_id INTEGER,
                love REAL,
                mercy REAL,
                justice REAL,
                law REAL,
                punishment REAL,
                forgiveness REAL,
                faith REAL,
                obedience REAL,
                sin REAL,
                grace REAL,
                peace REAL,
                war REAL,
                overall_moral_score REAL,
                FOREIGN KEY (verse_id) REFERENCES verses (id)
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_reference ON verses(reference)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_book ON verses(book)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_testament ON verses(testament)')
        
        conn.commit()
        conn.close()
    
    def load_bible_data(self) -> Optional[Dict]:
        """Load Bible data from JSON file"""
        bible_file = self.data_dir / "complete_bible.json"
        
        if not bible_file.exists():
            print(f"❌ Bible data not found at {bible_file}")
            return None
        
        try:
            with open(bible_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            print(f"✅ Loaded Bible data from {bible_file}")
            return data
        except Exception as e:
            print(f"❌ Error loading Bible data: {e}")
            return None
    
    def process_bible_to_database(self, bible_data: Dict):
        """Process Bible data and store in database"""
        print("🔄 Processing Bible data to database...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Clear existing data
        cursor.execute('DELETE FROM verses')
        cursor.execute('DELETE FROM moral_dimensions')
        
        verse_count = 0
        
        # Old Testament books (for testament classification)
        ot_books = {
            'Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy',
            'Joshua', 'Judges', 'Ruth', '1 Samuel', '2 Samuel', 
            '1 Kings', '2 Kings', '1 Chronicles', '2 Chronicles',
            'Ezra', 'Nehemiah', 'Esther', 'Job', 'Psalms', 'Proverbs',
            'Ecclesiastes', 'Song of Solomon', 'Isaiah', 'Jeremiah',
            'Lamentations', 'Ezekiel', 'Daniel', 'Hosea', 'Joel',
            'Amos', 'Obadiah', 'Jonah', 'Micah', 'Nahum', 'Habakkuk',
            'Zephaniah', 'Haggai', 'Zechariah', 'Malachi'
        }
        
        for book_name, book_data in bible_data.items():
            if not isinstance(book_data, dict):
                continue
                
            print(f"📝 Processing {book_name}...")
            testament = 'OT' if book_name in ot_books else 'NT'
            
            for chapter_num, chapter_data in book_data.items():
                if not isinstance(chapter_data, dict):
                    continue
                
                for verse_num, verse_text in chapter_data.items():
                    if not isinstance(verse_text, str) or not verse_text.strip():
                        continue
                    
                    reference = f"{book_name} {chapter_num}:{verse_num}"
                    word_count = len(verse_text.split())
                    
                    try:
                        cursor.execute('''
                            INSERT INTO verses (book, chapter, verse, text, testament, reference, word_count)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (book_name, int(chapter_num), int(verse_num), verse_text.strip(), 
                             testament, reference, word_count))
                        
                        verse_count += 1
                        
                        if verse_count % 1000 == 0:
                            print(f"  ✓ Processed {verse_count} verses...")
                            
                    except Exception as e:
                        print(f"  ⚠️  Error with {reference}: {e}")
        
        conn.commit()
        conn.close()
        
        print(f"✅ Stored {verse_count} verses in database")
        return verse_count
    
    def calculate_moral_dimensions(self, text: str) -> Dict[str, float]:
        """Calculate moral dimension scores for a verse"""
        moral_keywords = {
            'love': ['love', 'loves', 'loved', 'loving', 'loveth', 'charity', 'beloved', 'dear'],
            'mercy': ['mercy', 'merciful', 'compassion', 'compassionate', 'pity', 'grace', 'gracious', 'tender'],
            'justice': ['justice', 'just', 'judge', 'judgment', 'righteous', 'righteousness', 'equity', 'fair'],
            'law': ['law', 'laws', 'commandment', 'commandments', 'statute', 'ordinance', 'decree', 'precept'],
            'punishment': ['punish', 'punishment', 'wrath', 'vengeance', 'destroy', 'curse', 'condemn', 'death'],
            'forgiveness': ['forgive', 'forgiven', 'forgiveness', 'pardon', 'pardoned', 'remit', 'absolve'],
            'faith': ['faith', 'faithful', 'believe', 'belief', 'trust', 'trusting', 'confidence'],
            'obedience': ['obey', 'obedient', 'obedience', 'submit', 'submission', 'follow', 'heed'],
            'sin': ['sin', 'sins', 'sinful', 'sinner', 'iniquity', 'transgression', 'evil', 'wicked'],
            'grace': ['grace', 'gracious', 'graciously', 'favor', 'blessing', 'blessed', 'gift'],
            'peace': ['peace', 'peaceful', 'peaceable', 'calm', 'rest', 'quiet', 'harmony'],
            'war': ['war', 'battle', 'fight', 'sword', 'weapon', 'army', 'soldier', 'warfare']
        }
        
        text_lower = text.lower()
        word_count = len(text_lower.split())
        
        scores = {}
        for dimension, keywords in moral_keywords.items():
            count = sum(text_lower.count(keyword) for keyword in keywords)
            scores[dimension] = count / word_count if word_count > 0 else 0
        
        # Calculate overall moral score
        positive_dims = ['love', 'mercy', 'forgiveness', 'grace', 'peace', 'faith']
        negative_dims = ['punishment', 'sin', 'war']
        
        positive_score = sum(scores[dim] for dim in positive_dims)
        negative_score = sum(scores[dim] for dim in negative_dims)
        
        scores['overall_moral_score'] = positive_score - negative_score
        
        return scores
    
    def generate_embeddings(self):
        """Generate embeddings for all verses"""
        print("🧠 Loading sentence transformer model...")
        
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check current progress
        cursor.execute('SELECT COUNT(*) FROM verses WHERE embedding IS NOT NULL')
        existing_embeddings = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM verses')
        total_verses = cursor.fetchone()[0]
        
        if existing_embeddings == total_verses and existing_embeddings > 0:
            print(f"✅ Embeddings already exist for all {total_verses} verses")
            conn.close()
            return
        
        print(f"🔄 Generating embeddings for {total_verses - existing_embeddings} verses...")
        print("This may take 10-15 minutes...")
        
        # Get verses without embeddings
        cursor.execute('SELECT id, text FROM verses WHERE embedding IS NULL')
        verses_to_process = cursor.fetchall()
        
        batch_size = 50  # Smaller batches for stability
        processed = 0
        
        for i in range(0, len(verses_to_process), batch_size):
            batch = verses_to_process[i:i+batch_size]
            
            # Extract texts and IDs
            texts = [verse[1] for verse in batch]
            ids = [verse[0] for verse in batch]
            
            try:
                # Generate embeddings
                embeddings = self.model.encode(texts, show_progress_bar=False)
                
                # Store embeddings and calculate moral dimensions
                for verse_id, embedding, text in zip(ids, embeddings, texts):
                    embedding_blob = pickle.dumps(embedding.astype(np.float32))
                    
                    # Update verse with embedding
                    cursor.execute(
                        'UPDATE verses SET embedding = ? WHERE id = ?',
                        (embedding_blob, verse_id)
                    )
                    
                    # Calculate and store moral dimensions
                    moral_scores = self.calculate_moral_dimensions(text)
                    cursor.execute('''
                        INSERT INTO moral_dimensions 
                        (verse_id, love, mercy, justice, law, punishment, forgiveness,
                         faith, obedience, sin, grace, peace, war, overall_moral_score)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (verse_id, moral_scores['love'], moral_scores['mercy'],
                         moral_scores['justice'], moral_scores['law'], moral_scores['punishment'],
                         moral_scores['forgiveness'], moral_scores['faith'], moral_scores['obedience'],
                         moral_scores['sin'], moral_scores['grace'], moral_scores['peace'],
                         moral_scores['war'], moral_scores['overall_moral_score']))
                
                processed += len(batch)
                
                if processed % 500 == 0:
                    conn.commit()
                    progress = (existing_embeddings + processed) / total_verses * 100
                    print(f"  ✓ Generated: {existing_embeddings + processed}/{total_verses} ({progress:.1f}%)")
                
            except Exception as e:
                print(f"  ⚠️  Error processing batch: {e}")
                continue
        
        conn.commit()
        conn.close()
        
        print("✅ All embeddings and moral dimensions generated!")
    
    def find_similar_verses(self, query: str, top_k: int = 10) -> List[Dict]:
        """Find verses most similar to query"""
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
        
        # Generate query embedding
        query_embedding = self.model.encode([query])[0]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all verses with embeddings
        cursor.execute('''
            SELECT v.id, v.book, v.chapter, v.verse, v.text, v.testament, 
                   v.reference, v.embedding, m.love, m.mercy, m.justice, 
                   m.overall_moral_score
            FROM verses v
            LEFT JOIN moral_dimensions m ON v.id = m.verse_id
            WHERE v.embedding IS NOT NULL
        ''')
        
        verses = cursor.fetchall()
        conn.close()
        
        if not verses:
            return []
        
        print(f"🔍 Searching through {len(verses)} verses...")
        
        similarities = []
        
        for verse in verses:
            (verse_id, book, chapter, verse_num, text, testament, 
             reference, embedding_blob, love, mercy, justice, moral_score) = verse
            
            # Deserialize embedding
            verse_embedding = pickle.loads(embedding_blob)
            
            # Calculate similarity
            similarity = cosine_similarity([query_embedding], [verse_embedding])[0][0]
            
            similarities.append({
                'id': verse_id,
                'book': book,
                'chapter': chapter,
                'verse': verse_num,
                'text': text,
                'testament': testament,
                'reference': reference,
                'similarity': float(similarity),
                'moral_dimensions': {
                    'love': love or 0,
                    'mercy': mercy or 0,
                    'justice': justice or 0,
                    'overall_moral_score': moral_score or 0
                }
            })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        
        return similarities[:top_k]
    
    def get_verse_count(self) -> int:
        """Get total number of verses in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM verses')
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_embedding_count(self) -> int:
        """Get number of verses with embeddings"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM verses WHERE embedding IS NOT NULL')
        count = cursor.fetchone()[0]
        conn.close()
        return count

if __name__ == "__main__":
    processor = BibleEmbeddingsProcessor()
    
    # Load Bible data
    bible_data = processor.load_bible_data()
    
    if bible_data:
        # Process to database
        verse_count = processor.process_bible_to_database(bible_data)
        
        if verse_count > 0:
            # Generate embeddings
            processor.generate_embeddings()
            
            # Test similarity search
            print("\n🧪 Testing similarity search...")
            test_queries = [
                "I believe we should help those who cannot help themselves",
                "Love is more important than rules",
                "Forgiveness is better than revenge"
            ]
            
            for query in test_queries:
                print(f"\n🔍 Query: '{query}'")
                results = processor.find_similar_verses(query, top_k=3)
                
                for i, result in enumerate(results, 1):
                    print(f"  {i}. {result['reference']} ({result['similarity']:.3f})")
                    print(f"     \"{result['text'][:80]}...\"")
            
            print(f"\n✅ System ready with {processor.get_verse_count()} verses!")
            print(f"📊 Embeddings: {processor.get_embedding_count()}/{processor.get_verse_count()}")
        
    else:
        print("❌ No Bible data found. Run complete_bible_downloader.py first.")