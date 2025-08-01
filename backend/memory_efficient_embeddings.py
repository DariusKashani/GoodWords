#!/usr/bin/env python3
"""
Memory-efficient embeddings processor that prevents crashes
"""

import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
import json
from pathlib import Path
from functools import lru_cache
from contextlib import contextmanager
import psutil
import logging
from typing import List, Dict, Tuple, Optional
import gc

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MemoryEfficientEmbeddingsProcessor:
    def __init__(self, max_cache_size_mb=500):
        self.db_path = Path(__file__).parent / 'embeddings' / 'bible_embeddings.db'
        self.data_path = Path(__file__).parent / 'data' / 'complete_bible.json'
        
        # Memory management
        self.max_cache_size_mb = max_cache_size_mb
        self.embedding_cache = {}  # Limited cache for frequently accessed embeddings
        self.cache_size_bytes = 0
        self.max_cache_bytes = max_cache_size_mb * 1024 * 1024
        
        # Lazy load model only when needed
        self._model = None
        self._conn_pool = []  # Connection pool for database
        self.max_connections = 5
        
        # Load Bible data structure (small, just metadata)
        self._load_bible_structure()
        
    def _load_bible_structure(self):
        """Load just the structure, not the full text"""
        try:
            with open(self.data_path, 'r') as f:
                bible_data = json.load(f)
            
            # Count verses without storing texts
            self.total_verses = sum(
                sum(len(verses) for verses in chapters.values())
                for chapters in bible_data.values()
            )
            
            # Store just the book names for reference
            self.books = list(bible_data.keys())
            logger.info(f"Bible structure loaded: {self.total_verses} verses across {len(self.books)} books")
            
        except Exception as e:
            logger.error(f"Failed to load Bible structure: {e}")
            self.total_verses = 0
            self.books = []
    
    @property
    def model(self):
        """Lazy load the model only when needed"""
        if self._model is None:
            logger.info("Loading sentence transformer model...")
            self._model = SentenceTransformer('all-MiniLM-L6-v2')
            # Force CPU to save GPU memory
            self._model.to('cpu')
        return self._model
    
    @contextmanager
    def get_db_connection(self):
        """Get a database connection from the pool"""
        conn = None
        try:
            # Try to reuse a connection from the pool
            if self._conn_pool:
                conn = self._conn_pool.pop()
            else:
                conn = sqlite3.connect(self.db_path, check_same_thread=False)
                conn.row_factory = sqlite3.Row
            
            yield conn
            
            # Return connection to pool if pool isn't full
            if len(self._conn_pool) < self.max_connections:
                self._conn_pool.append(conn)
                conn = None
                
        finally:
            if conn:
                conn.close()
    
    def get_verse_count(self) -> int:
        """Get total verse count from Bible data"""
        return self.total_verses
    
    def get_embedding_count(self) -> int:
        """Get count of verses with embeddings from database"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM verses")
                return cursor.fetchone()[0]
        except:
            return 0
    
    def _check_memory(self) -> bool:
        """Check if we have enough memory to continue"""
        memory = psutil.virtual_memory()
        if memory.percent > 85:
            logger.warning(f"Memory usage critical: {memory.percent}%")
            # Clear cache if memory is low
            self._clear_cache()
            gc.collect()
            return False
        return True
    
    def _clear_cache(self):
        """Clear the embedding cache"""
        self.embedding_cache.clear()
        self.cache_size_bytes = 0
        logger.info("Embedding cache cleared")
    
    def _add_to_cache(self, verse_id: int, embedding: np.ndarray):
        """Add embedding to cache with size management"""
        embedding_bytes = embedding.nbytes
        
        # Check if adding this would exceed cache limit
        if self.cache_size_bytes + embedding_bytes > self.max_cache_bytes:
            # Remove oldest entries (simple FIFO)
            items_to_remove = len(self.embedding_cache) // 4  # Remove 25%
            for key in list(self.embedding_cache.keys())[:items_to_remove]:
                removed = self.embedding_cache.pop(key)
                self.cache_size_bytes -= removed.nbytes
        
        # Add to cache
        self.embedding_cache[verse_id] = embedding
        self.cache_size_bytes += embedding_bytes
    
    def search_similar_verses(self, query: str, top_k: int = 10) -> List[Dict]:
        """Search for verses similar to query using database operations"""
        if not self._check_memory():
            raise MemoryError("Insufficient memory for search operation")
        
        try:
            # Generate query embedding
            query_embedding = self.model.encode(query)
            
            # Search in database using SQL (more memory efficient than loading all)
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get a sample of embeddings to search through
                # This is more memory efficient than loading all embeddings
                cursor.execute("""
                    SELECT id, book, chapter, verse, text, testament, embedding
                    FROM verses
                    ORDER BY RANDOM()
                    LIMIT ?
                """, (min(5000, self.get_embedding_count()),))  # Limit search scope
                
                results = []
                for row in cursor:
                    # Decode embedding from blob
                    verse_embedding = np.frombuffer(row['embedding'], dtype=np.float32)
                    
                    # Calculate similarity
                    similarity = np.dot(query_embedding, verse_embedding) / (
                        np.linalg.norm(query_embedding) * np.linalg.norm(verse_embedding)
                    )
                    
                    results.append({
                        'book': row['book'],
                        'chapter': row['chapter'],
                        'verse': row['verse'],
                        'text': row['text'],
                        'testament': row['testament'],
                        'similarity': float(similarity)
                    })
                
                # Sort by similarity and return top k
                results.sort(key=lambda x: x['similarity'], reverse=True)
                return results[:top_k]
                
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def get_moral_evolution(self) -> Dict:
        """Get moral evolution data using database aggregation"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get moral dimension averages by book
                cursor.execute("""
                    SELECT book, 
                           COUNT(*) as verse_count,
                           AVG(justice_score) as avg_justice,
                           AVG(compassion_score) as avg_compassion,
                           AVG(humility_score) as avg_humility,
                           AVG(purity_score) as avg_purity
                    FROM verses
                    LEFT JOIN moral_dimensions ON verses.id = moral_dimensions.verse_id
                    GROUP BY book
                    ORDER BY id
                """)
                
                evolution = {}
                for row in cursor:
                    evolution[row['book']] = {
                        'verse_count': row['verse_count'],
                        'justice': row['avg_justice'] or 0,
                        'compassion': row['avg_compassion'] or 0,
                        'humility': row['avg_humility'] or 0,
                        'purity': row['avg_purity'] or 0
                    }
                
                return evolution
                
        except Exception as e:
            logger.error(f"Failed to get moral evolution: {e}")
            return {}
    
    def get_testament_comparison(self) -> Dict:
        """Compare Old vs New Testament using database"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Define testament boundaries
                ot_books = self.books[:39] if len(self.books) >= 39 else []
                nt_books = self.books[39:] if len(self.books) > 39 else []
                
                comparison = {'old_testament': {}, 'new_testament': {}}
                
                # Get OT stats
                if ot_books:
                    placeholders = ','.join('?' * len(ot_books))
                    cursor.execute(f"""
                        SELECT COUNT(*) as count,
                               AVG(justice_score) as justice,
                               AVG(compassion_score) as compassion
                        FROM verses
                        LEFT JOIN moral_dimensions ON verses.id = moral_dimensions.verse_id
                        WHERE book IN ({placeholders})
                    """, ot_books)
                    
                    row = cursor.fetchone()
                    if row:
                        comparison['old_testament'] = {
                            'verse_count': row['count'],
                            'avg_justice': row['justice'] or 0,
                            'avg_compassion': row['compassion'] or 0
                        }
                
                # Get NT stats
                if nt_books:
                    placeholders = ','.join('?' * len(nt_books))
                    cursor.execute(f"""
                        SELECT COUNT(*) as count,
                               AVG(justice_score) as justice,
                               AVG(compassion_score) as compassion
                        FROM verses
                        LEFT JOIN moral_dimensions ON verses.id = moral_dimensions.verse_id
                        WHERE book IN ({placeholders})
                    """, nt_books)
                    
                    row = cursor.fetchone()
                    if row:
                        comparison['new_testament'] = {
                            'verse_count': row['count'],
                            'avg_justice': row['justice'] or 0,
                            'avg_compassion': row['compassion'] or 0
                        }
                
                return comparison
                
        except Exception as e:
            logger.error(f"Failed to get testament comparison: {e}")
            return {'old_testament': {}, 'new_testament': {}}
    
    def __del__(self):
        """Cleanup connections on deletion"""
        for conn in self._conn_pool:
            conn.close()
        self._conn_pool.clear()

# Create a singleton instance
_processor_instance = None

def get_processor():
    """Get or create the processor instance"""
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = MemoryEfficientEmbeddingsProcessor()
    return _processor_instance