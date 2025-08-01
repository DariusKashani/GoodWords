"""
Flask API for GoodWords Bible Moral Evolution System
Serves React frontend with complete Bible data and embeddings
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import numpy as np
import pickle
from pathlib import Path
import sys
from typing import Dict, List

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from memory_efficient_embeddings import get_processor
import time
from functools import wraps
import psutil

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Request size limits
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max request size

# Initialize memory-efficient embeddings processor
processor = get_processor()

# Rate limiting decorator
def rate_limit(max_calls=10, window=60):
    def decorator(f):
        calls = []
        
        @wraps(f)
        def wrapped(*args, **kwargs):
            now = time.time()
            # Remove old calls outside window
            calls[:] = [call for call in calls if call > now - window]
            
            if len(calls) >= max_calls:
                return jsonify({'error': 'Rate limit exceeded'}), 429
                
            calls.append(now)
            return f(*args, **kwargs)
        return wrapped
    return decorator

# Memory check decorator
def check_memory(threshold=85):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            memory = psutil.virtual_memory()
            if memory.percent > threshold:
                return jsonify({
                    'error': 'Server memory usage too high',
                    'memory_percent': memory.percent
                }), 503
            return f(*args, **kwargs)
        return wrapped
    return decorator

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    verse_count = processor.get_verse_count()
    embedding_count = processor.get_embedding_count()
    
    return jsonify({
        'status': 'healthy',
        'total_verses': verse_count,
        'verses_with_embeddings': embedding_count,
        'completeness': embedding_count / verse_count * 100 if verse_count > 0 else 0
    })

@app.route('/api/search', methods=['POST'])
@rate_limit(max_calls=30, window=60)  # 30 searches per minute
@check_memory(threshold=85)
def search_verses():
    """Search for verses similar to user belief"""
    data = request.get_json()
    query = data.get('query', '').strip()
    top_k = min(data.get('top_k', 10), 50)  # Cap at 50 results
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        results = processor.search_similar_verses(query, top_k)
        
        return jsonify({
            'query': query,
            'results': results,
            'total_found': len(results)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/moral-evolution', methods=['GET'])
def get_moral_evolution():
    """Get moral evolution data by book"""
    try:
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Get book-level moral dimension averages
        cursor.execute('''
            SELECT 
                v.book,
                v.testament,
                COUNT(*) as verse_count,
                AVG(m.love) as avg_love,
                AVG(m.mercy) as avg_mercy,
                AVG(m.justice) as avg_justice,
                AVG(m.law) as avg_law,
                AVG(m.punishment) as avg_punishment,
                AVG(m.forgiveness) as avg_forgiveness,
                AVG(m.faith) as avg_faith,
                AVG(m.grace) as avg_grace,
                AVG(m.peace) as avg_peace,
                AVG(m.war) as avg_war,
                AVG(m.overall_moral_score) as avg_overall
            FROM verses v
            LEFT JOIN moral_dimensions m ON v.id = m.verse_id
            GROUP BY v.book, v.testament
            ORDER BY v.id
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        # Format results
        books_data = []
        for row in results:
            (book, testament, verse_count, avg_love, avg_mercy, avg_justice, 
             avg_law, avg_punishment, avg_forgiveness, avg_faith, avg_grace, 
             avg_peace, avg_war, avg_overall) = row
            
            books_data.append({
                'book': book,
                'testament': testament,
                'verse_count': verse_count,
                'moral_dimensions': {
                    'love': avg_love or 0,
                    'mercy': avg_mercy or 0,
                    'justice': avg_justice or 0,
                    'law': avg_law or 0,
                    'punishment': avg_punishment or 0,
                    'forgiveness': avg_forgiveness or 0,
                    'faith': avg_faith or 0,
                    'grace': avg_grace or 0,
                    'peace': avg_peace or 0,
                    'war': avg_war or 0,
                    'overall_moral_score': avg_overall or 0
                }
            })
        
        return jsonify({
            'books': books_data,
            'total_books': len(books_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/book/<book_name>/verses', methods=['GET'])
def get_book_verses(book_name):
    """Get all verses for a specific book"""
    try:
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT v.book, v.chapter, v.verse, v.text, v.reference,
                   m.love, m.mercy, m.justice, m.overall_moral_score
            FROM verses v
            LEFT JOIN moral_dimensions m ON v.id = m.verse_id
            WHERE v.book = ?
            ORDER BY v.chapter, v.verse
        ''', (book_name,))
        
        results = cursor.fetchall()
        conn.close()
        
        verses = []
        for row in results:
            (book, chapter, verse, text, reference, love, mercy, justice, overall) = row
            
            verses.append({
                'book': book,
                'chapter': chapter,
                'verse': verse,
                'text': text,
                'reference': reference,
                'moral_dimensions': {
                    'love': love or 0,
                    'mercy': mercy or 0,
                    'justice': justice or 0,
                    'overall_moral_score': overall or 0
                }
            })
        
        return jsonify({
            'book': book_name,
            'verses': verses,
            'total_verses': len(verses)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/testament-comparison', methods=['GET'])
def get_testament_comparison():
    """Compare Old Testament vs New Testament moral dimensions"""
    try:
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                v.testament,
                COUNT(*) as verse_count,
                AVG(m.love) as avg_love,
                AVG(m.mercy) as avg_mercy,
                AVG(m.justice) as avg_justice,
                AVG(m.law) as avg_law,
                AVG(m.punishment) as avg_punishment,
                AVG(m.forgiveness) as avg_forgiveness,
                AVG(m.faith) as avg_faith,
                AVG(m.grace) as avg_grace,
                AVG(m.peace) as avg_peace,
                AVG(m.war) as avg_war,
                AVG(m.overall_moral_score) as avg_overall
            FROM verses v
            LEFT JOIN moral_dimensions m ON v.id = m.verse_id
            GROUP BY v.testament
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        comparison = {}
        for row in results:
            (testament, verse_count, avg_love, avg_mercy, avg_justice, 
             avg_law, avg_punishment, avg_forgiveness, avg_faith, avg_grace, 
             avg_peace, avg_war, avg_overall) = row
            
            comparison[testament] = {
                'verse_count': verse_count,
                'moral_dimensions': {
                    'love': avg_love or 0,
                    'mercy': avg_mercy or 0,
                    'justice': avg_justice or 0,
                    'law': avg_law or 0,
                    'punishment': avg_punishment or 0,
                    'forgiveness': avg_forgiveness or 0,
                    'faith': avg_faith or 0,
                    'grace': avg_grace or 0,
                    'peace': avg_peace or 0,
                    'war': avg_war or 0,
                    'overall_moral_score': avg_overall or 0
                }
            }
        
        # Calculate changes
        if 'OT' in comparison and 'NT' in comparison:
            changes = {}
            for dim in comparison['OT']['moral_dimensions']:
                ot_val = comparison['OT']['moral_dimensions'][dim]
                nt_val = comparison['NT']['moral_dimensions'][dim]
                
                if ot_val != 0:
                    percent_change = ((nt_val - ot_val) / ot_val) * 100
                else:
                    percent_change = float('inf') if nt_val > 0 else 0
                
                changes[dim] = {
                    'absolute_change': nt_val - ot_val,
                    'percent_change': percent_change
                }
            
            comparison['changes'] = changes
        
        return jsonify(comparison)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/top-verses/<dimension>', methods=['GET'])
def get_top_verses_by_dimension(dimension):
    """Get top verses for a specific moral dimension"""
    top_k = request.args.get('top_k', 10, type=int)
    
    valid_dimensions = ['love', 'mercy', 'justice', 'law', 'punishment', 
                       'forgiveness', 'faith', 'grace', 'peace', 'war', 'overall_moral_score']
    
    if dimension not in valid_dimensions:
        return jsonify({'error': f'Invalid dimension. Must be one of: {valid_dimensions}'}), 400
    
    try:
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        cursor.execute(f'''
            SELECT v.book, v.chapter, v.verse, v.text, v.reference, v.testament,
                   m.{dimension}
            FROM verses v
            JOIN moral_dimensions m ON v.id = m.verse_id
            WHERE m.{dimension} IS NOT NULL
            ORDER BY m.{dimension} DESC
            LIMIT ?
        ''', (top_k,))
        
        results = cursor.fetchall()
        conn.close()
        
        verses = []
        for row in results:
            (book, chapter, verse, text, reference, testament, score) = row
            
            verses.append({
                'book': book,
                'chapter': chapter,
                'verse': verse,
                'text': text,
                'reference': reference,
                'testament': testament,
                'score': score
            })
        
        return jsonify({
            'dimension': dimension,
            'verses': verses,
            'total_found': len(verses)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_system_stats():
    """Get system statistics"""
    try:
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Basic counts
        cursor.execute('SELECT COUNT(*) FROM verses')
        total_verses = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM verses WHERE embedding IS NOT NULL')
        verses_with_embeddings = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT book) FROM verses')
        total_books = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM verses WHERE testament = "OT"')
        ot_verses = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM verses WHERE testament = "NT"')
        nt_verses = cursor.fetchone()[0]
        
        # Moral dimension stats
        cursor.execute('''
            SELECT 
                AVG(love) as avg_love,
                AVG(justice) as avg_justice,
                AVG(grace) as avg_grace,
                MAX(overall_moral_score) as max_moral,
                MIN(overall_moral_score) as min_moral
            FROM moral_dimensions
        ''')
        
        moral_stats = cursor.fetchone()
        conn.close()
        
        return jsonify({
            'total_verses': total_verses,
            'verses_with_embeddings': verses_with_embeddings,
            'total_books': total_books,
            'old_testament_verses': ot_verses,
            'new_testament_verses': nt_verses,
            'completeness_percent': (verses_with_embeddings / total_verses * 100) if total_verses > 0 else 0,
            'moral_stats': {
                'average_love': moral_stats[0] if moral_stats[0] else 0,
                'average_justice': moral_stats[1] if moral_stats[1] else 0,
                'average_grace': moral_stats[2] if moral_stats[2] else 0,
                'max_moral_score': moral_stats[3] if moral_stats[3] else 0,
                'min_moral_score': moral_stats[4] if moral_stats[4] else 0
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/category-similarity', methods=['GET'])
def get_category_similarity():
    """Calculate cosine similarity between biblical categories"""
    try:
        # Define book categories
        categories = {
            'Genesis': ['Genesis'],
            'The Law': ['Exodus', 'Leviticus', 'Numbers', 'Deuteronomy'],
            'The Prophets': ['Isaiah', 'Jeremiah', 'Lamentations', 'Ezekiel', 'Daniel',
                            'Hosea', 'Joel', 'Amos', 'Obadiah', 'Jonah', 'Micah',
                            'Nahum', 'Habakkuk', 'Zephaniah', 'Haggai', 'Zechariah', 'Malachi'],
            'Psalms': ['Psalms'],
            'Synoptics': ['Matthew', 'Mark', 'Luke'],
            'Gospel of John': ['John'],
            "Paul's Letters": ['Romans', '1 Corinthians', '2 Corinthians', 'Galatians',
                              'Ephesians', 'Philippians', 'Colossians', '1 Thessalonians',
                              '2 Thessalonians', '1 Timothy', '2 Timothy', 'Titus', 'Philemon'],
            "James's Letter": ['James'],
            "Peter's Letters": ['1 Peter', '2 Peter'],
            'Revelation': ['Revelation']
        }
        
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Get average embeddings for each category
        category_embeddings = {}
        
        for category, books in categories.items():
            placeholders = ','.join('?' * len(books))
            cursor.execute(f'''
                SELECT embedding
                FROM verses
                WHERE book IN ({placeholders})
                AND embedding IS NOT NULL
            ''', books)
            
            embeddings = []
            for row in cursor:
                # Decode embedding from blob
                embedding = np.frombuffer(row[0], dtype=np.float32)
                embeddings.append(embedding)
            
            if embeddings:
                # Calculate average embedding for category
                avg_embedding = np.mean(embeddings, axis=0)
                category_embeddings[category] = avg_embedding
        
        conn.close()
        
        # Calculate pairwise cosine similarities
        similarity_matrix = {}
        
        for cat1 in categories:
            if cat1 not in category_embeddings:
                continue
                
            similarity_matrix[cat1] = {}
            
            for cat2 in categories:
                if cat2 not in category_embeddings:
                    similarity_matrix[cat1][cat2] = None
                    continue
                    
                # Calculate cosine similarity
                emb1 = category_embeddings[cat1]
                emb2 = category_embeddings[cat2]
                
                similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
                similarity_matrix[cat1][cat2] = float(similarity)
        
        return jsonify({
            'categories': list(categories.keys()),
            'similarity_matrix': similarity_matrix
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/category-groups-similarity', methods=['POST'])
@check_memory(threshold=85)
def get_category_groups_similarity():
    """Calculate similarity between custom groups of biblical categories"""
    try:
        data = request.get_json()
        group1_categories = data.get('group1', [])
        group2_categories = data.get('group2', [])
        
        if not group1_categories or not group2_categories:
            return jsonify({'error': 'Both groups must have at least one category'}), 400
        
        # Define book categories
        all_categories = {
            'Genesis': ['Genesis'],
            'The Law': ['Exodus', 'Leviticus', 'Numbers', 'Deuteronomy'],
            'The Prophets': ['Isaiah', 'Jeremiah', 'Lamentations', 'Ezekiel', 'Daniel',
                            'Hosea', 'Joel', 'Amos', 'Obadiah', 'Jonah', 'Micah',
                            'Nahum', 'Habakkuk', 'Zephaniah', 'Haggai', 'Zechariah', 'Malachi'],
            'Psalms': ['Psalms'],
            'Synoptics': ['Matthew', 'Mark', 'Luke'],
            'Gospel of John': ['John'],
            "Paul's Letters": ['Romans', '1 Corinthians', '2 Corinthians', 'Galatians',
                              'Ephesians', 'Philippians', 'Colossians', '1 Thessalonians',
                              '2 Thessalonians', '1 Timothy', '2 Timothy', 'Titus', 'Philemon'],
            "James's Letter": ['James'],
            "Peter's Letters": ['1 Peter', '2 Peter'],
            'Revelation': ['Revelation']
        }
        
        conn = sqlite3.connect(processor.db_path)
        cursor = conn.cursor()
        
        # Get embeddings for each group
        def get_group_embedding(category_names):
            all_embeddings = []
            
            for cat_name in category_names:
                if cat_name not in all_categories:
                    continue
                    
                books = all_categories[cat_name]
                placeholders = ','.join('?' * len(books))
                cursor.execute(f'''
                    SELECT embedding
                    FROM verses
                    WHERE book IN ({placeholders})
                    AND embedding IS NOT NULL
                ''', books)
                
                for row in cursor:
                    embedding = np.frombuffer(row[0], dtype=np.float32)
                    all_embeddings.append(embedding)
            
            if not all_embeddings:
                return None
                
            # Return average embedding for the group
            return np.mean(all_embeddings, axis=0)
        
        # Get embeddings for both groups
        group1_embedding = get_group_embedding(group1_categories)
        group2_embedding = get_group_embedding(group2_categories)
        
        conn.close()
        
        if group1_embedding is None or group2_embedding is None:
            return jsonify({'error': 'Could not generate embeddings for one or both groups'}), 400
        
        # Calculate cosine similarity
        similarity = np.dot(group1_embedding, group2_embedding) / (
            np.linalg.norm(group1_embedding) * np.linalg.norm(group2_embedding)
        )
        
        return jsonify({
            'group1': group1_categories,
            'group2': group2_categories,
            'similarity': float(similarity),
            'available_categories': list(all_categories.keys())
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🚀 Starting GoodWords API Server")
    print("=" * 40)
    
    # Check system status
    verse_count = processor.get_verse_count()
    embedding_count = processor.get_embedding_count()
    
    print(f"📊 System Status:")
    print(f"   Total verses: {verse_count}")
    print(f"   Embeddings: {embedding_count}")
    print(f"   Completeness: {embedding_count/verse_count*100:.1f}%" if verse_count > 0 else "   Completeness: 0%")
    
    if verse_count == 0:
        print("\n⚠️  No Bible data found!")
        print("   Run complete_bible_downloader.py first")
    elif embedding_count == 0:
        print("\n⚠️  No embeddings found!")
        print("   Run embeddings_processor.py first")
    else:
        print("\n✅ System ready!")
    
    print(f"\n🌐 API Endpoints:")
    print(f"   GET  /api/health - System health check")
    print(f"   POST /api/search - Search verses by belief")
    print(f"   GET  /api/moral-evolution - Moral evolution by book")
    print(f"   GET  /api/testament-comparison - OT vs NT comparison")
    print(f"   GET  /api/top-verses/<dimension> - Top verses by dimension")
    print(f"   GET  /api/stats - System statistics")
    
    app.run(host='0.0.0.0', port=5001, debug=True)