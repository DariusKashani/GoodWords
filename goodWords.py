import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
import re
from dataclasses import dataclass
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import umap
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

@dataclass
class MoralPassage:
    """Represents a moral teaching or passage from religious text"""
    text: str
    source: str  # e.g., "Bible", "Quran", "Bhagavad Gita"
    book: str   # e.g., "Matthew", "Al-Baqarah", "Chapter 2"
    verse: str  # e.g., "5:44", "2:177", "2.47"
    moral_themes: List[str]  # e.g., ["forgiveness", "love", "justice"]
    embedding: Optional[np.ndarray] = None

class MoralMappingFramework:
    """Framework for creating moral mappings from religious texts"""
    
    def __init__(self):
        self.passages: List[MoralPassage] = []
        self.embeddings_matrix: Optional[np.ndarray] = None
        self.moral_clusters: Optional[Dict] = None
        self.anchor_concepts = {
            'love': ['love', 'compassion', 'kindness', 'mercy', 'caring'],
            'justice': ['justice', 'righteousness', 'fairness', 'equity'],
            'sacrifice': ['sacrifice', 'self-denial', 'giving', 'selflessness'],
            'wisdom': ['wisdom', 'understanding', 'knowledge', 'insight'],
            'forgiveness': ['forgiveness', 'pardon', 'mercy', 'grace'],
            'humility': ['humility', 'meekness', 'modesty', 'lowliness'],
            'obedience': ['obedience', 'submission', 'following', 'compliance'],
            'truth': ['truth', 'honesty', 'sincerity', 'faithfulness']
        }
    
    def load_sample_texts(self):
        """Load sample moral passages from various religious traditions"""
        sample_passages = [
            # Christian/Biblical
            MoralPassage(
                "Love your enemies and pray for those who persecute you",
                "Bible", "Matthew", "5:44", 
                ["love", "forgiveness", "non-violence"]
            ),
            MoralPassage(
                "Do unto others as you would have them do unto you",
                "Bible", "Matthew", "7:12",
                ["reciprocity", "justice", "empathy"]
            ),
            MoralPassage(
                "Blessed are the meek, for they will inherit the earth",
                "Bible", "Matthew", "5:5",
                ["humility", "patience", "reward"]
            ),
            
            # Islamic
            MoralPassage(
                "And whoever saves a life, it is as if he has saved all mankind",
                "Quran", "Al-Ma'idah", "5:32",
                ["life-preservation", "universal-value", "responsibility"]
            ),
            MoralPassage(
                "Be just: that is next to piety",
                "Quran", "Al-Ma'idah", "5:8",
                ["justice", "piety", "righteousness"]
            ),
            
            # Hindu/Buddhist-inspired
            MoralPassage(
                "The wise see that there is action in the midst of inaction and inaction in the midst of action",
                "Bhagavad Gita", "Chapter 4", "4.18",
                ["wisdom", "non-attachment", "understanding"]
            ),
            MoralPassage(
                "A person can rise through the efforts of his own mind; or draw himself down, in the same manner",
                "Bhagavad Gita", "Chapter 6", "6.5",
                ["self-responsibility", "personal-growth", "discipline"]
            ),
            
            # Jewish/Talmudic
            MoralPassage(
                "In a place where there are no humans, strive to be human",
                "Talmud", "Avot", "2:5",
                ["leadership", "moral-courage", "humanity"]
            ),
            
            # Buddhist-inspired
            MoralPassage(
                "Hatred is never appeased by hatred in this world. By non-hatred alone is hatred appeased",
                "Dhammapada", "Verses 1", "1.5",
                ["non-violence", "peace", "wisdom", "cycle-breaking"]
            )
        ]
        
        self.passages = sample_passages
        print(f"Loaded {len(self.passages)} sample moral passages")
        return self
    
    def simulate_embeddings(self):
        """Simulate embeddings for demonstration (replace with actual embedding model)"""
        # In real implementation, use OpenAI, Sentence-Transformers, etc.
        np.random.seed(42)  # For reproducible results
        
        embeddings = []
        for passage in self.passages:
            # Create somewhat meaningful embeddings based on moral themes
            base_embedding = np.random.normal(0, 0.1, 384)  # Base noise
            
            # Add signal based on moral themes
            for i, theme in enumerate(passage.moral_themes):
                if 'love' in theme or 'compassion' in theme:
                    base_embedding[0:50] += np.random.normal(2, 0.3, 50)
                if 'justice' in theme or 'righteousness' in theme:
                    base_embedding[50:100] += np.random.normal(2, 0.3, 50)
                if 'wisdom' in theme or 'understanding' in theme:
                    base_embedding[100:150] += np.random.normal(2, 0.3, 50)
                if 'humility' in theme or 'meek' in theme:
                    base_embedding[150:200] += np.random.normal(2, 0.3, 50)
                if 'forgiveness' in theme:
                    base_embedding[200:250] += np.random.normal(2, 0.3, 50)
                if 'non-violence' in theme or 'peace' in theme:
                    base_embedding[250:300] += np.random.normal(2, 0.3, 50)
            
            passage.embedding = base_embedding
            embeddings.append(base_embedding)
        
        self.embeddings_matrix = np.array(embeddings)
        print(f"Generated embeddings with shape: {self.embeddings_matrix.shape}")
        return self
    
    def cluster_moral_themes(self, n_clusters: int = 4, method: str = 'kmeans'):
        """Cluster passages by moral similarity"""
        if self.embeddings_matrix is None:
            raise ValueError("Must generate embeddings first")
        
        if method == 'kmeans':
            clusterer = KMeans(n_clusters=n_clusters, random_state=42)
        elif method == 'dbscan':
            clusterer = DBSCAN(eps=0.5, min_samples=2)
        
        cluster_labels = clusterer.fit_predict(self.embeddings_matrix)
        
        # Organize results
        clusters = {}
        for i, label in enumerate(cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append({
                'passage': self.passages[i],
                'index': i
            })
        
        self.moral_clusters = clusters
        print(f"Created {len(clusters)} moral clusters")
        
        # Print cluster summary
        for cluster_id, members in clusters.items():
            print(f"\nCluster {cluster_id} ({len(members)} passages):")
            for member in members:
                passage = member['passage']
                print(f"  • {passage.source}: {passage.text[:60]}...")
                print(f"    Themes: {', '.join(passage.moral_themes)}")
        
        return clusters
    
    def create_moral_map_2d(self, method: str = 'umap'):
        """Create 2D visualization of moral space"""
        if self.embeddings_matrix is None:
            raise ValueError("Must generate embeddings first")
        
        # Reduce dimensionality
        if method == 'umap':
            reducer = umap.UMAP(n_components=2, random_state=42)
        elif method == 'tsne':
            reducer = TSNE(n_components=2, random_state=42)
        elif method == 'pca':
            reducer = PCA(n_components=2)
        
        coords_2d = reducer.fit_transform(self.embeddings_matrix)
        
        # Prepare data for plotting
        plot_data = []
        colors = px.colors.qualitative.Set1
        
        for i, passage in enumerate(self.passages):
            plot_data.append({
                'x': coords_2d[i, 0],
                'y': coords_2d[i, 1],
                'text': passage.text[:100] + "..." if len(passage.text) > 100 else passage.text,
                'source': passage.source,
                'book': f"{passage.book} {passage.verse}",
                'themes': ", ".join(passage.moral_themes),
                'hover_text': f"<b>{passage.source}</b><br>{passage.book} {passage.verse}<br><br>{passage.text}<br><br>Themes: {', '.join(passage.moral_themes)}"
            })
        
        df = pd.DataFrame(plot_data)
        
        # Create interactive plot
        fig = px.scatter(
            df, x='x', y='y', 
            color='source',
            hover_data=['book', 'themes'],
            title=f"Moral Mapping of Religious Texts ({method.upper()})",
            labels={'x': f'{method.upper()} Dimension 1', 'y': f'{method.upper()} Dimension 2'}
        )
        
        fig.update_traces(
            hovertemplate="%{customdata[0]}<extra></extra>",
            customdata=df[['hover_text']].values
        )
        
        fig.update_layout(
            width=800, height=600,
            hovermode='closest'
        )
        
        return fig
    
    def find_moral_anchors(self):
        """Calculate distance to moral anchor concepts"""
        if self.embeddings_matrix is None:
            raise ValueError("Must generate embeddings first")
        
        # Simulate anchor embeddings (in real implementation, embed the anchor concept words)
        anchor_embeddings = {}
        for concept, keywords in self.anchor_concepts.items():
            # Simulate by creating embeddings that match the concept
            anchor_emb = np.random.normal(0, 0.1, 384)
            if concept == 'love':
                anchor_emb[0:50] += 3
            elif concept == 'justice':
                anchor_emb[50:100] += 3
            elif concept == 'wisdom':
                anchor_emb[100:150] += 3
            elif concept == 'humility':
                anchor_emb[150:200] += 3
            elif concept == 'forgiveness':
                anchor_emb[200:250] += 3
            
            anchor_embeddings[concept] = anchor_emb
        
        # Calculate similarities
        results = []
        for i, passage in enumerate(self.passages):
            passage_emb = self.embeddings_matrix[i]
            similarities = {}
            
            for concept, anchor_emb in anchor_embeddings.items():
                # Cosine similarity
                similarity = np.dot(passage_emb, anchor_emb) / (
                    np.linalg.norm(passage_emb) * np.linalg.norm(anchor_emb)
                )
                similarities[concept] = similarity
            
            results.append({
                'passage': passage.text[:50] + "...",
                'source': passage.source,
                'reference': f"{passage.book} {passage.verse}",
                **similarities
            })
        
        return pd.DataFrame(results)
    
    def generate_moral_report(self):
        """Generate a comprehensive moral analysis report"""
        if not self.passages:
            return "No passages loaded"
        
        report = []
        report.append("# Moral Mapping Analysis Report\n")
        
        # Basic statistics
        source_counts = {}
        all_themes = []
        for passage in self.passages:
            source_counts[passage.source] = source_counts.get(passage.source, 0) + 1
            all_themes.extend(passage.moral_themes)
        
        unique_themes = list(set(all_themes))
        theme_counts = {theme: all_themes.count(theme) for theme in unique_themes}
        
        report.append("## Dataset Overview")
        report.append(f"- Total passages analyzed: {len(self.passages)}")
        report.append(f"- Religious traditions: {len(source_counts)}")
        report.append(f"- Unique moral themes identified: {len(unique_themes)}")
        
        report.append("\n### Distribution by Source:")
        for source, count in sorted(source_counts.items()):
            report.append(f"- {source}: {count} passages")
        
        report.append("\n### Most Common Moral Themes:")
        sorted_themes = sorted(theme_counts.items(), key=lambda x: x[1], reverse=True)
        for theme, count in sorted_themes[:10]:
            report.append(f"- {theme}: {count} occurrences")
        
        if self.moral_clusters:
            report.append(f"\n## Clustering Analysis")
            report.append(f"- Number of moral clusters identified: {len(self.moral_clusters)}")
            
            for cluster_id, members in self.moral_clusters.items():
                if cluster_id >= 0:  # Skip noise cluster in DBSCAN
                    report.append(f"\n### Cluster {cluster_id} ({len(members)} passages)")
                    sources_in_cluster = [m['passage'].source for m in members]
                    source_dist = {src: sources_in_cluster.count(src) for src in set(sources_in_cluster)}
                    report.append(f"Source distribution: {source_dist}")
                    
                    # Show representative passages
                    for member in members[:2]:  # Show first 2
                        p = member['passage']
                        report.append(f"- *{p.source}*: \"{p.text}\" ({p.book} {p.verse})")
        
        return "\n".join(report)

# Example usage and demonstration
def run_moral_mapping_demo():
    """Run a complete demonstration of the moral mapping framework"""
    print("🕊️  Religious Text Moral Mapping Framework Demo")
    print("=" * 50)
    
    # Initialize and load data
    mapper = MoralMappingFramework()
    mapper.load_sample_texts()
    
    # Generate embeddings (simulate for demo)
    print("\n📊 Generating embeddings...")
    mapper.simulate_embeddings()
    
    # Cluster moral themes
    print("\n🎯 Clustering moral themes...")
    clusters = mapper.cluster_moral_themes(n_clusters=3)
    
    # Create moral anchor analysis
    print("\n⚓ Analyzing moral anchors...")
    anchor_df = mapper.find_moral_anchors()
    print("\nMoral Anchor Similarities (top 3 concepts per passage):")
    for _, row in anchor_df.iterrows():
        concepts = [(col, row[col]) for col in mapper.anchor_concepts.keys()]
        top_concepts = sorted(concepts, key=lambda x: x[1], reverse=True)[:3]
        concept_str = ", ".join([f"{c}:{s:.2f}" for c, s in top_concepts])
        print(f"  {row['source']}: {concept_str}")
    
    # Generate report
    print("\n📋 Generating comprehensive report...")
    report = mapper.generate_moral_report()
    
    return mapper, report

if __name__ == "__main__":
    mapper, report = run_moral_mapping_demo()
    print("\n" + "="*50)
    print(report)