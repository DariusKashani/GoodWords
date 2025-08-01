#!/usr/bin/env python3
"""
Continue generating embeddings for verses that don't have them yet
"""

import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
import psutil
import signal
import time
import gc
import logging
from typing import List, Dict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ContinueEmbeddingsProcessor:
    def __init__(self):
        self.MAX_BATCH_SIZE = 100
        self.MAX_MEMORY_PERCENT = 80
        self.BATCH_TIMEOUT = 300
        self.CHECKPOINT_INTERVAL = 500
        self.COOLING_PERIOD = 2
        
        self.shutdown_requested = False
        self.processed_count = 0
        
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        
    def _handle_shutdown(self, signum, frame):
        logger.warning("Shutdown requested - saving progress...")
        self.shutdown_requested = True
        
    def _check_memory(self):
        memory = psutil.virtual_memory()
        if memory.percent > self.MAX_MEMORY_PERCENT:
            logger.warning(f"Memory usage too high: {memory.percent}%")
            return False
        return True
        
    def process_remaining_embeddings(self):
        """Process only verses that don't have embeddings yet"""
        logger.info("Starting to process remaining embeddings...")
        
        # Initialize model
        try:
            logger.info("Loading sentence transformer model...")
            model = SentenceTransformer('all-MiniLM-L6-v2')
            model.to('cpu')  # Force CPU usage
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return
            
        # Connect to database
        conn = sqlite3.connect('embeddings/bible_embeddings.db')
        cursor = conn.cursor()
        
        # Count verses without embeddings
        cursor.execute("SELECT COUNT(*) FROM verses WHERE embedding IS NULL")
        remaining = cursor.fetchone()[0]
        logger.info(f"Verses without embeddings: {remaining}")
        
        if remaining == 0:
            logger.info("All verses already have embeddings!")
            return
            
        # Process in batches
        batch_count = 0
        start_time = time.time()
        
        while remaining > 0 and not self.shutdown_requested:
            # Check memory
            if not self._check_memory():
                logger.warning("Memory limit reached - stopping")
                break
                
            # Get batch of verses without embeddings
            cursor.execute("""
                SELECT id, text 
                FROM verses 
                WHERE embedding IS NULL 
                LIMIT ?
            """, (self.MAX_BATCH_SIZE,))
            
            batch = cursor.fetchall()
            if not batch:
                break
                
            logger.info(f"Processing batch of {len(batch)} verses (remaining: {remaining})")
            
            try:
                # Extract texts
                verse_ids = [row[0] for row in batch]
                texts = [row[1] for row in batch]
                
                # Generate embeddings
                embeddings = model.encode(texts, show_progress_bar=False)
                
                # Update database
                for i, verse_id in enumerate(verse_ids):
                    embedding_blob = embeddings[i].tobytes()
                    cursor.execute("""
                        UPDATE verses 
                        SET embedding = ? 
                        WHERE id = ?
                    """, (embedding_blob, verse_id))
                    self.processed_count += 1
                    
                # Commit batch
                conn.commit()
                batch_count += 1
                
                # Log progress
                if batch_count % 10 == 0:
                    memory = psutil.virtual_memory()
                    elapsed = time.time() - start_time
                    rate = self.processed_count / elapsed if elapsed > 0 else 0
                    logger.info(f"Progress: {self.processed_count} verses processed, "
                              f"Memory: {memory.percent:.1f}%, "
                              f"Rate: {rate:.1f} verses/sec")
                    
                # Clean up memory
                del embeddings
                gc.collect()
                
                # Cool down
                time.sleep(self.COOLING_PERIOD)
                
                # Update remaining count
                cursor.execute("SELECT COUNT(*) FROM verses WHERE embedding IS NULL")
                remaining = cursor.fetchone()[0]
                
            except Exception as e:
                logger.error(f"Error processing batch: {e}")
                break
                
        # Summary
        conn.close()
        elapsed = time.time() - start_time
        logger.info(f"""
        Processing complete!
        - Verses processed: {self.processed_count}
        - Time elapsed: {elapsed:.2f} seconds
        - Average speed: {self.processed_count/elapsed:.2f} verses/second
        - Shutdown requested: {self.shutdown_requested}
        """)

if __name__ == "__main__":
    processor = ContinueEmbeddingsProcessor()
    processor.process_remaining_embeddings()