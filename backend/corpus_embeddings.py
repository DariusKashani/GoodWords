"""
Large Text Corpus Embedding System
Analyzes entire biblical corpora and compares to cultural understanding
"""

import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import Dict, List, Tuple
import json
from sklearn.metrics.pairwise import cosine_similarity
import pickle
from pathlib import Path

class CorpusEmbeddingAnalyzer:
    def __init__(self, db_path="backend/embeddings/bible_embeddings.db"):
        self.db_path = db_path
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.corpus_definitions = {
            'OT': {'testament': 'OT'},
            'Synoptics': {'books': ['Matthew', 'Mark', 'Luke']},
            'John': {'books': ['John']},
            'Paul': {'books': ['Romans', 'I Corinthians', 'II Corinthians', 'Galatians', 
                             'Ephesians', 'Philippians', 'Colossians', 'I Thessalonians',
                             'II Thessalonians', 'I Timothy', 'II Timothy', 'Titus', 'Philemon']},
            'Peter': {'books': ['I Peter', 'II Peter']},
            'Total_Bible': {'testament': ['OT', 'NT']}
        }
    
    def get_corpus_text(self, corpus_name: str) -> str:
        """Extract all text for a specific corpus"""
        definition = self.corpus_definitions[corpus_name]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build query based on corpus definition
        if 'testament' in definition:
            if isinstance(definition['testament'], list):
                # Multiple testaments
                testament_list = "', '".join(definition['testament'])
                query = f"SELECT text FROM verses WHERE testament IN ('{testament_list}')"
            else:
                # Single testament
                query = f"SELECT text FROM verses WHERE testament = '{definition['testament']}'"
        elif 'books' in definition:
            # Specific books
            book_list = "', '".join(definition['books'])
            query = f"SELECT text FROM verses WHERE book IN ('{book_list}')"
        
        cursor.execute(query)
        verses = cursor.fetchall()
        conn.close()
        
        # Combine all verses into one large text
        full_text = ' '.join([verse[0] for verse in verses])
        return full_text
    
    def chunk_text(self, text: str, chunk_size: int = 400, overlap: int = 50) -> List[str]:
        """Split large text into overlapping chunks for embedding"""
        words = text.split()
        chunks = []
        
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = ' '.join(words[start:end])
            chunks.append(chunk)
            
            if end == len(words):
                break
            start = end - overlap
        
        return chunks
    
    def embed_corpus(self, corpus_name: str) -> Dict:
        """Create embedding representation for entire corpus"""
        print(f"📊 Processing corpus: {corpus_name}")
        
        # Get full text
        full_text = self.get_corpus_text(corpus_name)
        word_count = len(full_text.split())
        print(f"   Words: {word_count:,}")
        
        # Skip if no content
        if word_count == 0:
            print(f"   ⚠️  Skipping {corpus_name} - no content found")
            return None
        
        # Chunk the text
        chunks = self.chunk_text(full_text)
        print(f"   Chunks: {len(chunks)}")
        
        # Skip if no chunks
        if len(chunks) == 0:
            print(f"   ⚠️  Skipping {corpus_name} - no chunks created")
            return None
        
        # Embed each chunk
        print("   Generating embeddings...")
        chunk_embeddings = self.model.encode(chunks)
        
        # Create corpus-level embedding (weighted average)
        corpus_embedding = np.mean(chunk_embeddings, axis=0)
        
        return {
            'corpus_name': corpus_name,
            'word_count': word_count,
            'chunk_count': len(chunks),
            'corpus_embedding': corpus_embedding,
            'chunk_embeddings': chunk_embeddings,
            'chunks': chunks
        }
    
    def embed_cultural_concepts(self) -> Dict[str, np.ndarray]:
        """Embed cultural/popular understanding words"""
        cultural_concepts = [
            "Bible",
            "Holy Bible", 
            "Scripture",
            "Word of God",
            "Christian Bible",
            "Biblical teachings"
        ]
        
        concept_embeddings = {}
        for concept in cultural_concepts:
            embedding = self.model.encode([concept])[0]
            concept_embeddings[concept] = embedding
        
        return concept_embeddings
    
    def analyze_corpus_vs_culture(self, corpus_data: Dict, cultural_embeddings: Dict[str, np.ndarray]) -> Dict:
        """Compare corpus embedding to cultural concept embeddings"""
        corpus_embedding = corpus_data['corpus_embedding'].reshape(1, -1)
        
        similarities = {}
        for concept, concept_embedding in cultural_embeddings.items():
            concept_embedding = concept_embedding.reshape(1, -1)
            similarity = cosine_similarity(corpus_embedding, concept_embedding)[0][0]
            similarities[concept] = float(similarity)
        
        return {
            'corpus_name': corpus_data['corpus_name'],
            'cultural_similarities': similarities,
            'word_count': corpus_data['word_count'],
            'most_similar_concept': max(similarities, key=similarities.get),
            'max_similarity': max(similarities.values())
        }
    
    def compare_all_corpora(self) -> Dict:
        """Full analysis: all corpora vs cultural concepts"""
        print("🔬 Large Corpus Embedding Analysis")
        print("=" * 50)
        
        # Embed cultural concepts
        print("📖 Embedding cultural concepts...")
        cultural_embeddings = self.embed_cultural_concepts()
        
        # Process each corpus
        results = {}
        corpus_embeddings = {}
        
        for corpus_name in self.corpus_definitions.keys():
            try:
                # Embed corpus
                corpus_data = self.embed_corpus(corpus_name)
                
                # Skip if no data
                if corpus_data is None:
                    continue
                    
                corpus_embeddings[corpus_name] = corpus_data['corpus_embedding']
                
                # Compare to cultural concepts
                analysis = self.analyze_corpus_vs_culture(corpus_data, cultural_embeddings)
                results[corpus_name] = analysis
                
            except Exception as e:
                print(f"❌ Error processing {corpus_name}: {e}")
                continue
        
        # Inter-corpus similarities
        print("\n🔍 Computing inter-corpus similarities...")
        inter_corpus_similarities = {}
        corpus_names = list(corpus_embeddings.keys())
        
        for i, corpus1 in enumerate(corpus_names):
            inter_corpus_similarities[corpus1] = {}
            for j, corpus2 in enumerate(corpus_names):
                if i != j:
                    emb1 = corpus_embeddings[corpus1].reshape(1, -1)
                    emb2 = corpus_embeddings[corpus2].reshape(1, -1)
                    similarity = cosine_similarity(emb1, emb2)[0][0]
                    inter_corpus_similarities[corpus1][corpus2] = float(similarity)
        
        return {
            'cultural_analysis': results,
            'inter_corpus_similarities': inter_corpus_similarities,
            'cultural_concepts': list(cultural_embeddings.keys())
        }
    
    def save_analysis(self, analysis_results: Dict, filename: str = "corpus_analysis.json"):
        """Save analysis results"""
        output_path = Path("data") / filename
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(analysis_results, f, indent=2)
        
        print(f"💾 Analysis saved to: {output_path}")
        return output_path

def main():
    """Run the corpus embedding analysis"""
    analyzer = CorpusEmbeddingAnalyzer()
    
    # Full analysis
    results = analyzer.compare_all_corpora()
    
    # Save results
    analyzer.save_analysis(results)
    
    # Print summary
    print("\n📊 ANALYSIS SUMMARY")
    print("=" * 50)
    
    for corpus_name, analysis in results['cultural_analysis'].items():
        print(f"\n{corpus_name}:")
        print(f"  Words: {analysis['word_count']:,}")
        print(f"  Most similar to: '{analysis['most_similar_concept']}'")
        print(f"  Similarity: {analysis['max_similarity']:.3f}")
    
    print("\n🎯 INSIGHTS:")
    print("- Higher similarity = closer to cultural understanding")
    print("- Lower similarity = more distinct from popular perception")
    print("- Compare corpora to see theological distinctiveness")

if __name__ == "__main__":
    main()