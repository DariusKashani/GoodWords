#!/usr/bin/env python3
"""
Fix embeddings with consistent dimensions
"""

import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Connect to database
conn = sqlite3.connect('embeddings/bible_embeddings.db', check_same_thread=False)
cursor = conn.cursor()

# Check current embedding dimensions
cursor.execute("""
    SELECT id, LENGTH(embedding) as size 
    FROM verses 
    WHERE embedding IS NOT NULL 
    GROUP BY size
    LIMIT 10
""")
sizes = cursor.fetchall()
logger.info(f"Current embedding sizes: {sizes}")

# Load the correct model
model = SentenceTransformer('all-MiniLM-L6-v2')
test_embedding = model.encode("test")
expected_dim = len(test_embedding)
expected_bytes = expected_dim * 4  # float32
logger.info(f"Expected embedding dimension: {expected_dim}, bytes: {expected_bytes}")

# Find verses with wrong dimensions
cursor.execute(f"""
    SELECT COUNT(*) 
    FROM verses 
    WHERE embedding IS NOT NULL 
    AND LENGTH(embedding) != {expected_bytes}
""")
wrong_count = cursor.fetchone()[0]
logger.info(f"Verses with wrong embedding size: {wrong_count}")

if wrong_count > 0:
    # Fix embeddings with wrong dimensions
    logger.info("Regenerating embeddings with correct dimensions...")
    
    cursor.execute(f"""
        SELECT id, text 
        FROM verses 
        WHERE embedding IS NOT NULL 
        AND LENGTH(embedding) != {expected_bytes}
        LIMIT 10000
    """)
    
    batch = cursor.fetchall()
    for verse_id, text in batch:
        # Generate new embedding
        embedding = model.encode(text)
        embedding_blob = embedding.astype(np.float32).tobytes()
        
        # Update
        cursor.execute("""
            UPDATE verses 
            SET embedding = ? 
            WHERE id = ?
        """, (embedding_blob, verse_id))
        
    conn.commit()
    logger.info(f"Fixed {len(batch)} embeddings")
    
# Verify
cursor.execute(f"""
    SELECT COUNT(*) 
    FROM verses 
    WHERE embedding IS NOT NULL 
    AND LENGTH(embedding) = {expected_bytes}
""")
correct_count = cursor.fetchone()[0]
logger.info(f"Verses with correct embedding size: {correct_count}/31100")

conn.close()