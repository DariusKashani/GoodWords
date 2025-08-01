#!/usr/bin/env python3
"""
Quick script to finish the remaining embeddings
"""

import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load model
logger.info("Loading model...")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Connect to database
conn = sqlite3.connect('embeddings/bible_embeddings.db')
cursor = conn.cursor()

# Count remaining
cursor.execute("SELECT COUNT(*) FROM verses WHERE embedding IS NULL")
remaining = cursor.fetchone()[0]
logger.info(f"Remaining verses: {remaining}")

# Process all remaining in smaller batches
batch_size = 50
processed = 0

while remaining > 0:
    # Get batch
    cursor.execute("""
        SELECT id, text 
        FROM verses 
        WHERE embedding IS NULL 
        LIMIT ?
    """, (batch_size,))
    
    batch = cursor.fetchall()
    if not batch:
        break
        
    # Process
    verse_ids = [row[0] for row in batch]
    texts = [row[1] for row in batch]
    
    embeddings = model.encode(texts, show_progress_bar=False)
    
    # Update
    for i, verse_id in enumerate(verse_ids):
        embedding_blob = embeddings[i].tobytes()
        cursor.execute("""
            UPDATE verses 
            SET embedding = ? 
            WHERE id = ?
        """, (embedding_blob, verse_id))
        
    conn.commit()
    processed += len(batch)
    remaining -= len(batch)
    
    logger.info(f"Processed {processed} verses, {remaining} remaining")
    
logger.info("Done!")