#!/usr/bin/env python3
"""
Generate moral dimension scores for all Bible verses using embeddings
"""

import sqlite3
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
import logging
from tqdm import tqdm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Moral dimension keywords for similarity scoring
MORAL_DIMENSIONS = {
    'love': ['love', 'compassion', 'kindness', 'caring', 'affection', 'mercy', 'grace'],
    'mercy': ['mercy', 'forgiveness', 'compassion', 'grace', 'pardon', 'clemency'],
    'justice': ['justice', 'righteousness', 'fairness', 'judgment', 'equity', 'law'],
    'law': ['law', 'commandment', 'statute', 'ordinance', 'decree', 'rule', 'regulation'],
    'punishment': ['punishment', 'wrath', 'judgment', 'vengeance', 'penalty', 'retribution'],
    'forgiveness': ['forgiveness', 'pardon', 'mercy', 'reconciliation', 'redemption'],
    'faith': ['faith', 'belief', 'trust', 'confidence', 'devotion', 'loyalty'],
    'grace': ['grace', 'favor', 'blessing', 'gift', 'kindness', 'benevolence'],
    'peace': ['peace', 'harmony', 'tranquility', 'rest', 'calm', 'serenity'],
    'war': ['war', 'battle', 'conflict', 'fight', 'warfare', 'violence', 'sword'],
    'obedience': ['obedience', 'submission', 'compliance', 'following', 'obeying'],
    'sin': ['sin', 'transgression', 'iniquity', 'wrongdoing', 'evil', 'wickedness']
}

def generate_moral_dimensions():
    """Generate moral dimension scores for all verses"""
    db_path = Path(__file__).parent / 'embeddings' / 'bible_embeddings.db'
    
    # Load model
    logger.info("Loading sentence transformer model...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Generate embeddings for moral dimensions
    logger.info("Generating moral dimension embeddings...")
    dimension_embeddings = {}
    for dimension, keywords in MORAL_DIMENSIONS.items():
        keyword_text = ' '.join(keywords)
        dimension_embeddings[dimension] = model.encode(keyword_text)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # First, clear existing moral_dimensions table
    logger.info("Clearing existing moral dimensions...")
    cursor.execute("DELETE FROM moral_dimensions")
    
    # Get all verses with embeddings
    cursor.execute("""
        SELECT id, text, embedding 
        FROM verses 
        WHERE embedding IS NOT NULL
        ORDER BY id
    """)
    
    verses = cursor.fetchall()
    logger.info(f"Processing {len(verses)} verses...")
    
    batch_size = 100
    for i in tqdm(range(0, len(verses), batch_size)):
        batch = verses[i:i+batch_size]
        
        for verse_id, text, embedding_blob in batch:
            # Decode embedding
            verse_embedding = np.frombuffer(embedding_blob, dtype=np.float32)
            
            # Calculate similarity scores for each dimension
            scores = {}
            for dimension, dim_embedding in dimension_embeddings.items():
                # Cosine similarity
                similarity = np.dot(verse_embedding, dim_embedding) / (
                    np.linalg.norm(verse_embedding) * np.linalg.norm(dim_embedding)
                )
                # Convert to 0-1 scale (similarity can be negative)
                scores[dimension] = max(0, similarity)
            
            # Calculate overall moral score (average of positive dimensions minus negative)
            positive_dims = ['love', 'mercy', 'forgiveness', 'faith', 'grace', 'peace', 'obedience']
            negative_dims = ['punishment', 'war', 'sin']
            
            positive_score = sum(scores.get(d, 0) for d in positive_dims) / len(positive_dims)
            negative_score = sum(scores.get(d, 0) for d in negative_dims) / len(negative_dims)
            overall_score = max(0, positive_score - negative_score)
            
            # Insert into moral_dimensions table
            cursor.execute("""
                INSERT INTO moral_dimensions 
                (verse_id, love, mercy, justice, law, punishment, forgiveness, 
                 faith, obedience, sin, grace, peace, war, overall_moral_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                verse_id,
                scores.get('love', 0),
                scores.get('mercy', 0),
                scores.get('justice', 0),
                scores.get('law', 0),
                scores.get('punishment', 0),
                scores.get('forgiveness', 0),
                scores.get('faith', 0),
                scores.get('grace', 0),
                scores.get('peace', 0),
                scores.get('war', 0),
                scores.get('obedience', 0),
                scores.get('sin', 0),
                overall_score
            ))
        
        # Commit batch
        conn.commit()
    
    logger.info("Moral dimensions generation complete!")
    
    # Verify
    cursor.execute("SELECT COUNT(*) FROM moral_dimensions")
    count = cursor.fetchone()[0]
    logger.info(f"Total moral dimension entries: {count}")
    
    # Show sample scores
    cursor.execute("""
        SELECT v.book, v.chapter, v.verse, v.text,
               m.love, m.justice, m.mercy, m.overall_moral_score
        FROM verses v
        JOIN moral_dimensions m ON v.id = m.verse_id
        WHERE m.overall_moral_score > 0
        ORDER BY m.overall_moral_score DESC
        LIMIT 5
    """)
    
    logger.info("\nTop 5 verses by overall moral score:")
    for row in cursor.fetchall():
        book, chapter, verse, text, love, justice, mercy, overall = row
        logger.info(f"{book} {chapter}:{verse} - Overall: {overall:.3f}, Love: {love:.3f}")
        logger.info(f"  {text[:100]}...")
    
    conn.close()

if __name__ == "__main__":
    generate_moral_dimensions()