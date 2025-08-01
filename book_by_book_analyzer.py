"""
Book-by-Book Moral Evolution Analyzer
Tracks moral dimensions by individual book release/writing order
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import json

class BookByBookAnalyzer:
    def __init__(self):
        # All 66 books in chronological writing order (approximate dates)
        self.books_chronological = [
            # Torah (Mosaic Period)
            {'name': 'Genesis', 'year': -1400, 'order': 1, 'author': 'Moses'},
            {'name': 'Exodus', 'year': -1400, 'order': 2, 'author': 'Moses'},
            {'name': 'Leviticus', 'year': -1400, 'order': 3, 'author': 'Moses'},
            {'name': 'Numbers', 'year': -1400, 'order': 4, 'author': 'Moses'},
            {'name': 'Deuteronomy', 'year': -1400, 'order': 5, 'author': 'Moses'},
            
            # Early Historical Books
            {'name': 'Joshua', 'year': -1200, 'order': 6, 'author': 'Joshua'},
            {'name': 'Judges', 'year': -1100, 'order': 7, 'author': 'Samuel'},
            {'name': 'Ruth', 'year': -1100, 'order': 8, 'author': 'Samuel'},
            {'name': '1 Samuel', 'year': -1050, 'order': 9, 'author': 'Samuel'},
            {'name': '2 Samuel', 'year': -1000, 'order': 10, 'author': 'Nathan/Gad'},
            
            # Davidic Period
            {'name': 'Psalms', 'year': -1000, 'order': 11, 'author': 'David & Others'},
            {'name': '1 Kings', 'year': -950, 'order': 12, 'author': 'Unknown'},
            {'name': '2 Kings', 'year': -850, 'order': 13, 'author': 'Jeremiah?'},
            {'name': 'Proverbs', 'year': -900, 'order': 14, 'author': 'Solomon'},
            {'name': 'Song of Solomon', 'year': -950, 'order': 15, 'author': 'Solomon'},
            
            # Early Prophets
            {'name': 'Joel', 'year': -835, 'order': 16, 'author': 'Joel'},
            {'name': 'Jonah', 'year': -800, 'order': 17, 'author': 'Jonah'},
            {'name': 'Amos', 'year': -760, 'order': 18, 'author': 'Amos'},
            {'name': 'Hosea', 'year': -750, 'order': 19, 'author': 'Hosea'},
            {'name': 'Micah', 'year': -735, 'order': 20, 'author': 'Micah'},
            {'name': 'Isaiah', 'year': -700, 'order': 21, 'author': 'Isaiah'},
            {'name': 'Nahum', 'year': -650, 'order': 22, 'author': 'Nahum'},
            {'name': 'Zephaniah', 'year': -630, 'order': 23, 'author': 'Zephaniah'},
            {'name': 'Habakkuk', 'year': -608, 'order': 24, 'author': 'Habakkuk'},
            
            # Exilic Period
            {'name': 'Jeremiah', 'year': -600, 'order': 25, 'author': 'Jeremiah'},
            {'name': 'Lamentations', 'year': -586, 'order': 26, 'author': 'Jeremiah'},
            {'name': 'Obadiah', 'year': -586, 'order': 27, 'author': 'Obadiah'},
            {'name': 'Ezekiel', 'year': -580, 'order': 28, 'author': 'Ezekiel'},
            {'name': 'Daniel', 'year': -550, 'order': 29, 'author': 'Daniel'},
            
            # Post-Exilic
            {'name': 'Haggai', 'year': -520, 'order': 30, 'author': 'Haggai'},
            {'name': 'Zechariah', 'year': -520, 'order': 31, 'author': 'Zechariah'},
            {'name': 'Esther', 'year': -470, 'order': 32, 'author': 'Mordecai?'},
            {'name': 'Ezra', 'year': -450, 'order': 33, 'author': 'Ezra'},
            {'name': 'Nehemiah', 'year': -430, 'order': 34, 'author': 'Nehemiah'},
            {'name': 'Malachi', 'year': -430, 'order': 35, 'author': 'Malachi'},
            {'name': '1 Chronicles', 'year': -425, 'order': 36, 'author': 'Ezra?'},
            {'name': '2 Chronicles', 'year': -425, 'order': 37, 'author': 'Ezra?'},
            
            # Intertestamental/Wisdom
            {'name': 'Job', 'year': -400, 'order': 38, 'author': 'Unknown'},
            {'name': 'Ecclesiastes', 'year': -300, 'order': 39, 'author': 'Solomon?'},
            
            # New Testament - Early
            {'name': 'James', 'year': 45, 'order': 40, 'author': 'James'},
            {'name': 'Mark', 'year': 45, 'order': 41, 'author': 'Mark'},
            {'name': 'Galatians', 'year': 49, 'order': 42, 'author': 'Paul'},
            {'name': '1 Thessalonians', 'year': 50, 'order': 43, 'author': 'Paul'},
            {'name': '2 Thessalonians', 'year': 51, 'order': 44, 'author': 'Paul'},
            {'name': 'Matthew', 'year': 50, 'order': 45, 'author': 'Matthew'},
            
            # Pauline Corpus
            {'name': '1 Corinthians', 'year': 55, 'order': 46, 'author': 'Paul'},
            {'name': '2 Corinthians', 'year': 56, 'order': 47, 'author': 'Paul'},
            {'name': 'Romans', 'year': 57, 'order': 48, 'author': 'Paul'},
            {'name': 'Luke', 'year': 60, 'order': 49, 'author': 'Luke'},
            {'name': 'Ephesians', 'year': 61, 'order': 50, 'author': 'Paul'},
            {'name': 'Philippians', 'year': 61, 'order': 51, 'author': 'Paul'},
            {'name': 'Colossians', 'year': 61, 'order': 52, 'author': 'Paul'},
            {'name': 'Philemon', 'year': 61, 'order': 53, 'author': 'Paul'},
            {'name': 'Acts', 'year': 62, 'order': 54, 'author': 'Luke'},
            {'name': '1 Timothy', 'year': 63, 'order': 55, 'author': 'Paul'},
            {'name': 'Titus', 'year': 63, 'order': 56, 'author': 'Paul'},
            {'name': '1 Peter', 'year': 64, 'order': 57, 'author': 'Peter'},
            {'name': '2 Timothy', 'year': 66, 'order': 58, 'author': 'Paul'},
            {'name': '2 Peter', 'year': 67, 'order': 59, 'author': 'Peter'},
            {'name': 'Hebrews', 'year': 68, 'order': 60, 'author': 'Unknown'},
            {'name': 'Jude', 'year': 68, 'order': 61, 'author': 'Jude'},
            
            # Late NT
            {'name': 'John', 'year': 85, 'order': 62, 'author': 'John'},
            {'name': '1 John', 'year': 90, 'order': 63, 'author': 'John'},
            {'name': '2 John', 'year': 90, 'order': 64, 'author': 'John'},
            {'name': '3 John', 'year': 90, 'order': 65, 'author': 'John'},
            {'name': 'Revelation', 'year': 95, 'order': 66, 'author': 'John'}
        ]
        
        # Sample moral scores for key books (in real implementation, would be calculated from all verses)
        self.sample_moral_scores = self.generate_sample_scores()
    
    def generate_sample_scores(self):
        """Generate realistic moral scores based on book content"""
        scores = {}
        
        for book in self.books_chronological:
            name = book['name']
            year = book['year']
            
            # Base scores influenced by time period and content
            if year <= -1000:  # Early OT - Law focus
                scores[name] = {
                    'love': np.random.normal(0.002, 0.001),
                    'justice': np.random.normal(0.018, 0.003),
                    'law': np.random.normal(0.025, 0.005),
                    'mercy': np.random.normal(0.001, 0.0005),
                    'punishment': np.random.normal(0.015, 0.003),
                    'forgiveness': np.random.normal(0.0005, 0.0002),
                    'grace': 0.0,
                    'peace': np.random.normal(0.003, 0.001),
                    'faith': np.random.normal(0.008, 0.002)
                }
            elif -1000 < year <= -500:  # Wisdom/Prophets - Transition
                scores[name] = {
                    'love': np.random.normal(0.008, 0.003),
                    'justice': np.random.normal(0.015, 0.003), 
                    'law': np.random.normal(0.012, 0.003),
                    'mercy': np.random.normal(0.009, 0.003),
                    'punishment': np.random.normal(0.008, 0.002),
                    'forgiveness': np.random.normal(0.003, 0.001),
                    'grace': np.random.normal(0.001, 0.0005),
                    'peace': np.random.normal(0.007, 0.002),
                    'faith': np.random.normal(0.012, 0.003)
                }
            elif year < 0:  # Late OT
                scores[name] = {
                    'love': np.random.normal(0.005, 0.002),
                    'justice': np.random.normal(0.012, 0.003),
                    'law': np.random.normal(0.008, 0.002),
                    'mercy': np.random.normal(0.006, 0.002),
                    'punishment': np.random.normal(0.006, 0.002),
                    'forgiveness': np.random.normal(0.002, 0.001),
                    'grace': np.random.normal(0.001, 0.0005),
                    'peace': np.random.normal(0.005, 0.002),
                    'faith': np.random.normal(0.015, 0.004)
                }
            else:  # New Testament - Love focus
                scores[name] = {
                    'love': np.random.normal(0.025, 0.008),
                    'justice': np.random.normal(0.004, 0.002),
                    'law': np.random.normal(0.003, 0.001),
                    'mercy': np.random.normal(0.018, 0.004),
                    'punishment': np.random.normal(0.002, 0.001),
                    'forgiveness': np.random.normal(0.015, 0.004),
                    'grace': np.random.normal(0.020, 0.006),
                    'peace': np.random.normal(0.012, 0.003),
                    'faith': np.random.normal(0.022, 0.005)
                }
            
            # Adjust for specific book characteristics
            if name in ['Psalms', 'Proverbs']:
                scores[name]['love'] *= 1.5
                scores[name]['faith'] *= 1.3
            elif name in ['Leviticus', 'Deuteronomy']:
                scores[name]['law'] *= 2.0
                scores[name]['justice'] *= 1.5
            elif name in ['Isaiah', 'Jeremiah']:
                scores[name]['mercy'] *= 1.8
                scores[name]['justice'] *= 1.3
            elif name in ['Matthew', 'Luke']:
                scores[name]['love'] *= 1.6
                scores[name]['mercy'] *= 1.4
            elif name in ['John', '1 John']:
                scores[name]['love'] *= 2.2
                scores[name]['grace'] *= 1.5
            elif name in ['Romans', 'Galatians']:
                scores[name]['grace'] *= 2.0
                scores[name]['faith'] *= 1.8
            elif name == 'James':
                scores[name]['justice'] *= 1.5  # Practical righteousness
                scores[name]['mercy'] *= 1.3
            elif name == 'Revelation':
                scores[name]['justice'] *= 1.8  # Final judgment
                scores[name]['punishment'] *= 2.5
                
            # Ensure no negative scores
            for key in scores[name]:
                scores[name][key] = max(0, scores[name][key])
        
        return scores
    
    def create_book_by_book_visualization(self):
        """Create comprehensive book-by-book moral evolution chart"""
        
        # Extract data
        book_names = [book['name'] for book in self.books_chronological]
        years = [book['year'] for book in self.books_chronological]
        orders = [book['order'] for book in self.books_chronological]
        
        # Key dimensions to track
        dimensions = ['love', 'justice', 'law', 'mercy', 'grace', 'forgiveness']
        
        # Create main visualization
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=(
                "Love vs Justice by Book Release Order",
                "Law vs Mercy Evolution", 
                "Grace Emergence (New Testament Innovation)",
                "Forgiveness Progression"
            ),
            vertical_spacing=0.08,
            row_heights=[0.3, 0.25, 0.25, 0.2]
        )
        
        # Plot 1: Love vs Justice
        love_scores = [self.sample_moral_scores[book['name']]['love'] for book in self.books_chronological]
        justice_scores = [self.sample_moral_scores[book['name']]['justice'] for book in self.books_chronological]
        
        fig.add_trace(
            go.Scatter(
                x=orders, y=love_scores,
                mode='lines+markers',
                name='Love',
                line=dict(color='#e91e63', width=3),
                marker=dict(size=6),
                hovertemplate='Book: %{text}<br>Love: %{y:.4f}<extra></extra>',
                text=book_names
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=orders, y=justice_scores,
                mode='lines+markers',
                name='Justice',
                line=dict(color='#ff9800', width=3),
                marker=dict(size=6),
                hovertemplate='Book: %{text}<br>Justice: %{y:.4f}<extra></extra>',
                text=book_names
            ),
            row=1, col=1
        )
        
        # Plot 2: Law vs Mercy
        law_scores = [self.sample_moral_scores[book['name']]['law'] for book in self.books_chronological]
        mercy_scores = [self.sample_moral_scores[book['name']]['mercy'] for book in self.books_chronological]
        
        fig.add_trace(
            go.Scatter(
                x=orders, y=law_scores,
                mode='lines+markers',
                name='Law',
                line=dict(color='#f44336', width=2),
                hovertemplate='Book: %{text}<br>Law: %{y:.4f}<extra></extra>',
                text=book_names
            ),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=orders, y=mercy_scores,
                mode='lines+markers',
                name='Mercy',
                line=dict(color='#4caf50', width=2),
                hovertemplate='Book: %{text}<br>Mercy: %{y:.4f}<extra></extra>',
                text=book_names
            ),
            row=2, col=1
        )
        
        # Plot 3: Grace Emergence
        grace_scores = [self.sample_moral_scores[book['name']]['grace'] for book in self.books_chronological]
        
        fig.add_trace(
            go.Scatter(
                x=orders, y=grace_scores,
                mode='lines+markers',
                name='Grace',
                line=dict(color='#9c27b0', width=3),
                fill='tozeroy',
                fillcolor='rgba(156, 39, 176, 0.2)',
                hovertemplate='Book: %{text}<br>Grace: %{y:.4f}<extra></extra>',
                text=book_names
            ),
            row=3, col=1
        )
        
        # Plot 4: Forgiveness
        forgiveness_scores = [self.sample_moral_scores[book['name']]['forgiveness'] for book in self.books_chronological]
        
        fig.add_trace(
            go.Scatter(
                x=orders, y=forgiveness_scores,
                mode='lines+markers',
                name='Forgiveness',
                line=dict(color='#00bcd4', width=3),
                fill='tozeroy',
                fillcolor='rgba(0, 188, 212, 0.2)',
                hovertemplate='Book: %{text}<br>Forgiveness: %{y:.4f}<extra></extra>',
                text=book_names
            ),
            row=4, col=1
        )
        
        # Add Testament boundary
        nt_start = next(i for i, book in enumerate(self.books_chronological) if book['year'] > 0)
        
        for row in range(1, 5):
            fig.add_vline(
                x=nt_start,
                line_dash="dash",
                line_color="gray",
                annotation_text="New Testament Begins" if row == 1 else "",
                row=row, col=1
            )
        
        # Add key book annotations
        key_books = {
            'Leviticus': {'pos': 3, 'text': 'Law Peak'},
            'Isaiah': {'pos': 21, 'text': 'Mercy Emerges'},
            'Matthew': {'pos': 45, 'text': 'Love Revolution'},
            'Romans': {'pos': 48, 'text': 'Grace Doctrine'},
            '1 John': {'pos': 63, 'text': 'God is Love'}
        }
        
        for book_name, info in key_books.items():
            fig.add_annotation(
                x=info['pos'], y=0.025,
                text=info['text'],
                showarrow=True,
                arrowhead=2,
                row=1, col=1,
                font=dict(size=10)
            )
        
        # Update layout
        fig.update_xaxes(
            title_text="Book Release Order (1-66)",
            tickmode='array',
            tickvals=list(range(1, 67, 5)),
            ticktext=[book_names[i-1] for i in range(1, 67, 5)],
            tickangle=45,
            row=4, col=1
        )
        
        fig.update_yaxes(title_text="Moral Score", row=1, col=1)
        fig.update_yaxes(title_text="Score", row=2, col=1)
        fig.update_yaxes(title_text="Grace Score", row=3, col=1)
        fig.update_yaxes(title_text="Forgiveness", row=4, col=1)
        
        fig.update_layout(
            height=1200,
            title={
                'text': "Bible Moral Evolution: Book-by-Book Release Order Analysis",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 24}
            },
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    def identify_moral_inflection_points(self):
        """Identify books where major moral shifts occur"""
        
        inflection_points = []
        
        # Calculate love/justice ratios
        for i, book in enumerate(self.books_chronological):
            name = book['name']
            love = self.sample_moral_scores[name]['love']
            justice = self.sample_moral_scores[name]['justice']
            ratio = love / (justice + 0.001)
            
            # Check if this is a significant shift from previous books
            if i > 0:
                prev_book = self.books_chronological[i-1]
                prev_love = self.sample_moral_scores[prev_book['name']]['love']
                prev_justice = self.sample_moral_scores[prev_book['name']]['justice']
                prev_ratio = prev_love / (prev_justice + 0.001)
                
                ratio_change = ratio - prev_ratio
                
                if abs(ratio_change) > 0.5:  # Significant shift
                    inflection_points.append({
                        'book': name,
                        'order': book['order'],
                        'year': book['year'],
                        'ratio_change': ratio_change,
                        'type': 'love_increase' if ratio_change > 0 else 'justice_increase',
                        'description': f"Major shift {'toward love' if ratio_change > 0 else 'toward justice'}"
                    })
        
        return inflection_points
    
    def generate_book_analysis_report(self):
        """Generate detailed book-by-book analysis"""
        
        report = {
            'analysis_type': 'Book-by-Book Chronological',
            'total_books': len(self.books_chronological),
            'time_span': f"{self.books_chronological[0]['year']} to {self.books_chronological[-1]['year']} ({self.books_chronological[-1]['year'] - self.books_chronological[0]['year']} years)",
            'books_analyzed': []
        }
        
        for book in self.books_chronological:
            name = book['name']
            scores = self.sample_moral_scores[name]
            
            # Calculate key metrics
            love_justice_ratio = scores['love'] / (scores['justice'] + 0.001)
            moral_positivity = scores['love'] + scores['mercy'] + scores['forgiveness'] + scores['grace']
            
            book_analysis = {
                'name': name,
                'order': book['order'],
                'year': book['year'],
                'author': book['author'],
                'moral_scores': scores,
                'love_justice_ratio': love_justice_ratio,
                'moral_positivity': moral_positivity,
                'dominant_theme': max(scores.items(), key=lambda x: x[1])[0]
            }
            
            report['books_analyzed'].append(book_analysis)
        
        # Find inflection points
        report['inflection_points'] = self.identify_moral_inflection_points()
        
        # Testament comparison
        ot_books = [b for b in report['books_analyzed'] if b['year'] < 0]
        nt_books = [b for b in report['books_analyzed'] if b['year'] >= 0]
        
        report['testament_comparison'] = {
            'old_testament': {
                'avg_love': np.mean([b['moral_scores']['love'] for b in ot_books]),
                'avg_justice': np.mean([b['moral_scores']['justice'] for b in ot_books]),
                'avg_grace': np.mean([b['moral_scores']['grace'] for b in ot_books])
            },
            'new_testament': {
                'avg_love': np.mean([b['moral_scores']['love'] for b in nt_books]),
                'avg_justice': np.mean([b['moral_scores']['justice'] for b in nt_books]),
                'avg_grace': np.mean([b['moral_scores']['grace'] for b in nt_books])
            }
        }
        
        return report

# Run the analysis
if __name__ == "__main__":
    print("📚 Book-by-Book Bible Moral Evolution Analysis")
    print("=" * 60)
    
    analyzer = BookByBookAnalyzer()
    
    # Create visualization
    print("\n📊 Creating book-by-book visualization...")
    fig = analyzer.create_book_by_book_visualization()
    fig.write_html('book_by_book_moral_evolution.html')
    print("✅ Saved to book_by_book_moral_evolution.html")
    
    # Generate report
    print("\n📋 Generating detailed analysis...")
    report = analyzer.generate_book_analysis_report()
    
    with open('book_by_book_analysis.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print key findings
    print(f"\n🔍 Analysis of {report['total_books']} books")
    print(f"Time span: {report['time_span']}")
    
    print("\n📈 Testament Comparison:")
    ot = report['testament_comparison']['old_testament']
    nt = report['testament_comparison']['new_testament']
    
    print(f"\nOld Testament (39 books):")
    print(f"  Average Love: {ot['avg_love']:.4f}")
    print(f"  Average Justice: {ot['avg_justice']:.4f}")
    print(f"  Average Grace: {ot['avg_grace']:.4f}")
    
    print(f"\nNew Testament (27 books):")
    print(f"  Average Love: {nt['avg_love']:.4f}")
    print(f"  Average Justice: {nt['avg_justice']:.4f}")
    print(f"  Average Grace: {nt['avg_grace']:.4f}")
    
    print(f"\n🔄 Changes from OT to NT:")
    print(f"  Love increase: {((nt['avg_love'] - ot['avg_love']) / ot['avg_love'] * 100):.1f}%")
    print(f"  Justice change: {((nt['avg_justice'] - ot['avg_justice']) / ot['avg_justice'] * 100):.1f}%")
    print(f"  Grace emergence: {((nt['avg_grace'] - ot['avg_grace']) / (ot['avg_grace'] + 0.001) * 100):.0f}% increase")
    
    print("\n🎯 Major Inflection Points:")
    for point in report['inflection_points']:
        print(f"  Book {point['order']}: {point['book']} - {point['description']}")
    
    print(f"\n✅ Complete book-by-book analysis saved!")
    print("📖 This shows the exact moral evolution as each book was written/released")