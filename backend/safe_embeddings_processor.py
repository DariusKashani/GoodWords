#!/usr/bin/env python3
"""
Safe embeddings processor with guardrails to prevent crashes
"""

import os
import json
import sqlite3
import numpy as np
import psutil
import signal
import time
import gc
from datetime import datetime
from sentence_transformers import SentenceTransformer
from contextlib import contextmanager
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SafeEmbeddingsProcessor:
    def __init__(self):
        # Resource limits
        self.MAX_BATCH_SIZE = 100  # Process max 100 verses at a time
        self.MAX_MEMORY_PERCENT = 80  # Stop if memory usage exceeds 80%
        self.BATCH_TIMEOUT = 300  # 5 minutes per batch
        self.CHECKPOINT_INTERVAL = 500  # Save progress every 500 verses
        self.COOLING_PERIOD = 2  # Seconds between batches
        
        # State management
        self.shutdown_requested = False
        self.processed_count = 0
        self.checkpoint_file = 'embeddings_checkpoint.json'
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        
    def _handle_shutdown(self, signum, frame):
        """Handle graceful shutdown"""
        logger.warning("Shutdown requested - saving progress...")
        self.shutdown_requested = True
        
    def _check_memory(self):
        """Check if memory usage is within safe limits"""
        memory = psutil.virtual_memory()
        if memory.percent > self.MAX_MEMORY_PERCENT:
            logger.warning(f"Memory usage too high: {memory.percent}%")
            return False
        return True
        
    def _save_checkpoint(self, last_processed_id):
        """Save processing checkpoint"""
        checkpoint = {
            'last_processed_id': last_processed_id,
            'processed_count': self.processed_count,
            'timestamp': datetime.now().isoformat()
        }
        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint, f)
        logger.info(f"Checkpoint saved: {self.processed_count} verses processed")
        
    def _load_checkpoint(self):
        """Load previous checkpoint if exists"""
        if os.path.exists(self.checkpoint_file):
            with open(self.checkpoint_file, 'r') as f:
                checkpoint = json.load(f)
            logger.info(f"Resuming from checkpoint: {checkpoint['processed_count']} verses already processed")
            return checkpoint.get('last_processed_id', 0)
        return 0
        
    @contextmanager
    def _timeout(self, seconds):
        """Context manager for timeout"""
        def timeout_handler(signum, frame):
            raise TimeoutError(f"Operation timed out after {seconds} seconds")
            
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(seconds)
        try:
            yield
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
            
    def process_embeddings(self):
        """Process Bible embeddings with safety guardrails"""
        logger.info("Starting safe embeddings processing...")
        
        # Load Bible data
        try:
            with open('data/complete_bible.json', 'r') as f:
                bible_data = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load Bible data: {e}")
            return
            
        # Count total verses
        total_verses = sum(
            sum(len(verses) for verses in chapters.values())
            for chapters in bible_data.values()
        )
        logger.info(f"Total verses to process: {total_verses}")
        
        # Initialize model with CPU to save memory
        try:
            logger.info("Loading sentence transformer model...")
            model = SentenceTransformer('all-MiniLM-L6-v2')
            model.to('cpu')  # Force CPU usage to prevent GPU memory issues
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return
            
        # Initialize database
        conn = sqlite3.connect('embeddings/bible_embeddings.db')
        cursor = conn.cursor()
        
        # Create tables if not exists (match existing schema)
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
            CREATE TABLE IF NOT EXISTS processing_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                verses_processed INTEGER,
                memory_usage REAL,
                processing_time REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        
        # Load checkpoint
        last_processed_id = self._load_checkpoint()
        
        # Old Testament books (first 39)
        ot_books = ['Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy', 
                   'Joshua', 'Judges', 'Ruth', '1 Samuel', '2 Samuel', 
                   '1 Kings', '2 Kings', '1 Chronicles', '2 Chronicles', 'Ezra', 
                   'Nehemiah', 'Esther', 'Job', 'Psalms', 'Proverbs', 
                   'Ecclesiastes', 'Song of Solomon', 'Isaiah', 'Jeremiah', 
                   'Lamentations', 'Ezekiel', 'Daniel', 'Hosea', 'Joel', 
                   'Amos', 'Obadiah', 'Jonah', 'Micah', 'Nahum', 
                   'Habakkuk', 'Zephaniah', 'Haggai', 'Zechariah', 'Malachi']
        
        # Prepare verses for batch processing
        verses_list = []
        verse_id = 0
        
        for book, chapters in bible_data.items():
            testament = 'Old' if book in ot_books else 'New'
            
            for chapter_num, verses in chapters.items():
                for verse_num, verse_text in verses.items():
                    verse_id += 1
                    if verse_id > last_processed_id:
                        reference = f"{book} {chapter_num}:{verse_num}"
                        word_count = len(verse_text.split())
                        
                        verses_list.append({
                            'id': verse_id,
                            'book': book,
                            'chapter': int(chapter_num),
                            'verse': int(verse_num),
                            'text': verse_text,
                            'testament': testament,
                            'reference': reference,
                            'word_count': word_count
                        })
                        
        logger.info(f"Verses to process: {len(verses_list)}")
        
        # Process in batches
        batch_start = 0
        start_time = time.time()
        
        while batch_start < len(verses_list) and not self.shutdown_requested:
            # Check memory before processing batch
            if not self._check_memory():
                logger.warning("Memory limit reached - stopping processing")
                break
                
            # Get current batch
            batch_end = min(batch_start + self.MAX_BATCH_SIZE, len(verses_list))
            batch = verses_list[batch_start:batch_end]
            
            logger.info(f"Processing batch {batch_start}-{batch_end} of {len(verses_list)}")
            
            try:
                # Process batch with timeout
                with self._timeout(self.BATCH_TIMEOUT):
                    # Extract texts for embedding
                    texts = [v['text'] for v in batch]
                    
                    # Generate embeddings
                    embeddings = model.encode(texts, show_progress_bar=False)
                    
                    # Store in database
                    for i, verse in enumerate(batch):
                        embedding_blob = embeddings[i].tobytes()
                        cursor.execute('''
                            INSERT OR REPLACE INTO verses 
                            (book, chapter, verse, text, testament, reference, word_count, embedding)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (verse['book'], verse['chapter'], verse['verse'], 
                             verse['text'], verse['testament'], verse['reference'],
                             verse['word_count'], embedding_blob))
                        self.processed_count += 1
                        
                    # Commit batch
                    conn.commit()
                    
                    # Record stats
                    memory = psutil.virtual_memory()
                    cursor.execute('''
                        INSERT INTO processing_stats (verses_processed, memory_usage, processing_time)
                        VALUES (?, ?, ?)
                    ''', (self.processed_count, memory.percent, time.time() - start_time))
                    conn.commit()
                    
                    # Save checkpoint periodically
                    if self.processed_count % self.CHECKPOINT_INTERVAL == 0:
                        self._save_checkpoint(batch[-1]['id'])
                        
                    # Clear memory
                    del embeddings
                    gc.collect()
                    
                    # Cool down between batches
                    time.sleep(self.COOLING_PERIOD)
                    
            except TimeoutError:
                logger.error(f"Batch {batch_start}-{batch_end} timed out")
                break
            except Exception as e:
                logger.error(f"Error processing batch: {e}")
                break
                
            batch_start = batch_end
            
        # Final checkpoint
        if batch_start > 0:
            self._save_checkpoint(verses_list[min(batch_start-1, len(verses_list)-1)]['id'])
            
        # Clean up
        conn.close()
        
        # Summary
        elapsed = time.time() - start_time
        logger.info(f"""
        Processing complete!
        - Verses processed: {self.processed_count}
        - Time elapsed: {elapsed:.2f} seconds
        - Average speed: {self.processed_count/elapsed:.2f} verses/second
        - Shutdown requested: {self.shutdown_requested}
        """)
        
        # Clean up checkpoint if fully processed
        if self.processed_count >= total_verses and os.path.exists(self.checkpoint_file):
            os.remove(self.checkpoint_file)
            logger.info("Checkpoint file removed - processing complete")

if __name__ == "__main__":
    processor = SafeEmbeddingsProcessor()
    processor.process_embeddings()