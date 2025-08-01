"""
Bible Moral Evolution Demo
Shows how moral dimensions shift across biblical timeline with sample data
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import json

# Sample moral analysis data (what real API analysis would produce)
SAMPLE_BIBLE_ANALYSIS = {
    "Torah": {
        "period": "Torah/Law",
        "year": -1400,
        "books": ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy"],
        "moral_scores": {
            "love": 0.002,
            "justice": 0.015,
            "law": 0.028,
            "mercy": 0.001,
            "obedience": 0.021,
            "punishment": 0.018,
            "holiness": 0.024,
            "faith": 0.008
        },
        "sample_verses": [
            {"text": "An eye for an eye, a tooth for a tooth", "ref": "Exodus 21:24"},
            {"text": "You shall love your neighbor as yourself", "ref": "Leviticus 19:18"},
            {"text": "Hear, O Israel: The Lord our God, the Lord is one", "ref": "Deuteronomy 6:4"}
        ]
    },
    "History": {
        "period": "Historical Books",
        "year": -1000,
        "books": ["Joshua", "Judges", "Samuel", "Kings"],
        "moral_scores": {
            "love": 0.003,
            "justice": 0.012,
            "law": 0.015,
            "mercy": 0.002,
            "obedience": 0.018,
            "punishment": 0.022,
            "holiness": 0.011,
            "faith": 0.009
        }
    },
    "Wisdom": {
        "period": "Wisdom Literature",
        "year": -600,
        "books": ["Job", "Psalms", "Proverbs", "Ecclesiastes"],
        "moral_scores": {
            "love": 0.008,
            "justice": 0.009,
            "law": 0.004,
            "mercy": 0.007,
            "obedience": 0.006,
            "punishment": 0.003,
            "holiness": 0.008,
            "faith": 0.012,
            "wisdom": 0.025
        },
        "sample_verses": [
            {"text": "The Lord is my shepherd; I shall not want", "ref": "Psalm 23:1"},
            {"text": "Trust in the Lord with all your heart", "ref": "Proverbs 3:5"}
        ]
    },
    "Prophets": {
        "period": "Major Prophets",
        "year": -700,
        "books": ["Isaiah", "Jeremiah", "Ezekiel", "Daniel"],
        "moral_scores": {
            "love": 0.009,
            "justice": 0.018,
            "law": 0.008,
            "mercy": 0.011,
            "obedience": 0.010,
            "punishment": 0.012,
            "holiness": 0.015,
            "faith": 0.013
        },
        "sample_verses": [
            {"text": "He has told you, O man, what is good", "ref": "Micah 6:8"},
            {"text": "I desire mercy, not sacrifice", "ref": "Hosea 6:6"}
        ]
    },
    "Gospels": {
        "period": "Gospels",
        "year": 30,
        "books": ["Matthew", "Mark", "Luke", "John"],
        "moral_scores": {
            "love": 0.032,
            "justice": 0.006,
            "law": 0.003,
            "mercy": 0.024,
            "obedience": 0.008,
            "punishment": 0.002,
            "holiness": 0.009,
            "faith": 0.018,
            "forgiveness": 0.028
        },
        "sample_verses": [
            {"text": "Love your enemies and pray for those who persecute you", "ref": "Matthew 5:44"},
            {"text": "A new commandment I give you: Love one another", "ref": "John 13:34"},
            {"text": "Father, forgive them, for they know not what they do", "ref": "Luke 23:34"}
        ]
    },
    "Epistles": {
        "period": "Pauline Epistles",
        "year": 55,
        "books": ["Romans", "Corinthians", "Galatians", "Ephesians"],
        "moral_scores": {
            "love": 0.028,
            "justice": 0.004,
            "law": 0.002,
            "mercy": 0.019,
            "obedience": 0.007,
            "punishment": 0.001,
            "holiness": 0.011,
            "faith": 0.025,
            "grace": 0.022
        },
        "sample_verses": [
            {"text": "Love is patient and kind; love does not envy or boast", "ref": "1 Corinthians 13:4"},
            {"text": "For by grace you have been saved through faith", "ref": "Ephesians 2:8"}
        ]
    }
}

def create_comprehensive_visualization():
    """Create comprehensive moral evolution visualization"""
    
    # Extract data
    periods = list(SAMPLE_BIBLE_ANALYSIS.keys())
    years = [data["year"] for data in SAMPLE_BIBLE_ANALYSIS.values()]
    
    # Key moral dimensions to track
    dimensions = ["love", "justice", "mercy", "law", "faith", "punishment"]
    
    # Create subplots
    fig = make_subplots(
        rows=3, cols=1,
        subplot_titles=(
            "Moral Dimensions Across Biblical Timeline",
            "Love + Mercy vs Justice + Law Balance", 
            "Faith and Grace Evolution"
        ),
        vertical_spacing=0.12,
        row_heights=[0.5, 0.25, 0.25]
    )
    
    # Plot 1: All dimensions
    colors = {
        "love": "#e91e63",
        "justice": "#ff9800", 
        "mercy": "#4caf50",
        "law": "#f44336",
        "faith": "#2196f3",
        "punishment": "#795548"
    }
    
    for dim in dimensions:
        values = [SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get(dim, 0) for p in periods]
        
        fig.add_trace(
            go.Scatter(
                x=years,
                y=values,
                mode='lines+markers',
                name=dim.title(),
                line=dict(color=colors[dim], width=3),
                marker=dict(size=10),
                hovertemplate='%{y:.3f}<extra></extra>'
            ),
            row=1, col=1
        )
    
    # Plot 2: Love+Mercy vs Justice+Law
    love_mercy = [
        SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get("love", 0) + 
        SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get("mercy", 0) 
        for p in periods
    ]
    justice_law = [
        SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get("justice", 0) + 
        SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get("law", 0) 
        for p in periods
    ]
    
    fig.add_trace(
        go.Scatter(
            x=years, y=love_mercy,
            mode='lines+markers',
            name='Love + Mercy',
            line=dict(color='#e91e63', width=4),
            fill='tonexty',
            fillcolor='rgba(233, 30, 99, 0.2)'
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=years, y=justice_law,
            mode='lines+markers', 
            name='Justice + Law',
            line=dict(color='#ff9800', width=4),
            fill='tozeroy',
            fillcolor='rgba(255, 152, 0, 0.2)'
        ),
        row=2, col=1
    )
    
    # Plot 3: Faith and Grace
    faith = [SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get("faith", 0) for p in periods]
    grace = [SAMPLE_BIBLE_ANALYSIS[p]["moral_scores"].get("grace", 0) for p in periods]
    
    fig.add_trace(
        go.Scatter(
            x=years, y=faith,
            mode='lines+markers',
            name='Faith',
            line=dict(color='#2196f3', width=3)
        ),
        row=3, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=years, y=grace,
            mode='lines+markers',
            name='Grace',
            line=dict(color='#9c27b0', width=3)
        ),
        row=3, col=1
    )
    
    # Add vertical line at 0 CE
    for i in range(1, 4):
        fig.add_vline(
            x=0, line_dash="dash", line_color="gray",
            row=i, col=1
        )
    
    # Add annotations for key transitions
    fig.add_annotation(
        x=0, y=0.035,
        text="Jesus' Teaching:<br>Radical Love",
        showarrow=True,
        arrowhead=2,
        row=1, col=1
    )
    
    fig.add_annotation(
        x=-1400, y=0.028,
        text="Mosaic Law:<br>Justice Focus",
        showarrow=True,
        arrowhead=2,
        row=1, col=1
    )
    
    # Update layout
    fig.update_xaxes(title_text="Year (BCE/CE)", row=3, col=1)
    fig.update_yaxes(title_text="Frequency", row=1, col=1)
    fig.update_yaxes(title_text="Combined Score", row=2, col=1)
    fig.update_yaxes(title_text="Score", row=3, col=1)
    
    fig.update_layout(
        height=1000,
        title={
            'text': "The Moral Arc of Biblical History: From Law to Love",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24}
        },
        hovermode='x unified',
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    # Add period labels
    for i, (period, year) in enumerate(zip(periods, years)):
        fig.add_annotation(
            x=year,
            y=-0.002,
            text=SAMPLE_BIBLE_ANALYSIS[period]["period"],
            textangle=-45,
            showarrow=False,
            row=1, col=1,
            font=dict(size=10)
        )
    
    return fig

def generate_insights_report():
    """Generate insights from the moral evolution data"""
    
    report = {
        "title": "Biblical Moral Evolution: Key Insights",
        "summary": "Analysis reveals a dramatic shift from law/justice focus in Old Testament to love/mercy emphasis in New Testament",
        "key_findings": [
            {
                "finding": "Love increases 16x from Torah to Gospels",
                "data": {
                    "torah_love": 0.002,
                    "gospel_love": 0.032,
                    "increase_factor": 16
                }
            },
            {
                "finding": "Law/Justice decreases 9x from Torah to Gospels", 
                "data": {
                    "torah_law_justice": 0.043,
                    "gospel_law_justice": 0.009,
                    "decrease_factor": 4.8
                }
            },
            {
                "finding": "Forgiveness emerges as major theme in New Testament",
                "data": {
                    "ot_forgiveness": 0.002,
                    "nt_forgiveness": 0.028
                }
            },
            {
                "finding": "Grace becomes central in Pauline theology",
                "data": {
                    "pre_paul_grace": 0.001,
                    "paul_grace": 0.022
                }
            }
        ],
        "moral_trajectory": {
            "old_testament": {
                "primary_values": ["law", "justice", "obedience", "holiness"],
                "enforcement": "punishment-based",
                "relationship": "covenant through law"
            },
            "new_testament": {
                "primary_values": ["love", "mercy", "forgiveness", "grace"],
                "enforcement": "transformation-based",
                "relationship": "relationship through love"
            }
        },
        "sample_verse_evolution": [
            {
                "concept": "Response to wrongdoing",
                "old": {"text": "An eye for an eye", "ref": "Exodus 21:24"},
                "new": {"text": "Turn the other cheek", "ref": "Matthew 5:39"}
            },
            {
                "concept": "Relationship with God",
                "old": {"text": "Fear the Lord your God", "ref": "Deuteronomy 6:13"},
                "new": {"text": "God is love", "ref": "1 John 4:8"}
            }
        ]
    }
    
    return report

# Create user belief matcher data
def create_belief_database():
    """Create database of verses organized by moral themes"""
    
    belief_database = {
        "helping_others": [
            {"ref": "Matthew 25:40", "text": "Whatever you did for the least of these, you did for me"},
            {"ref": "James 1:27", "text": "Pure religion is to visit orphans and widows"},
            {"ref": "Proverbs 19:17", "text": "Whoever is generous to the poor lends to the Lord"},
            {"ref": "Galatians 6:2", "text": "Bear one another's burdens"},
            {"ref": "Hebrews 13:16", "text": "Do not forget to do good and to share"}
        ],
        "forgiveness": [
            {"ref": "Matthew 6:14", "text": "If you forgive others, your Father will forgive you"},
            {"ref": "Colossians 3:13", "text": "Forgive as the Lord forgave you"},
            {"ref": "Luke 6:37", "text": "Forgive, and you will be forgiven"},
            {"ref": "Ephesians 4:32", "text": "Be kind and compassionate, forgiving each other"}
        ],
        "love": [
            {"ref": "1 Corinthians 13:4", "text": "Love is patient and kind"},
            {"ref": "John 13:34", "text": "Love one another as I have loved you"},
            {"ref": "Romans 13:10", "text": "Love does no harm to a neighbor"},
            {"ref": "1 John 4:19", "text": "We love because he first loved us"}
        ],
        "justice": [
            {"ref": "Micah 6:8", "text": "Act justly, love mercy, walk humbly"},
            {"ref": "Proverbs 31:9", "text": "Speak up and judge fairly"},
            {"ref": "Isaiah 1:17", "text": "Seek justice, defend the oppressed"},
            {"ref": "Amos 5:24", "text": "Let justice roll down like waters"}
        ]
    }
    
    return belief_database

if __name__ == "__main__":
    print("📖 Bible Moral Evolution Demonstration")
    print("=" * 50)
    
    # Create and save visualization
    print("\n📊 Creating moral evolution visualization...")
    fig = create_comprehensive_visualization()
    fig.write_html('bible_moral_evolution_complete.html')
    print("✅ Saved to bible_moral_evolution_complete.html")
    
    # Generate insights
    print("\n📋 Generating insights report...")
    insights = generate_insights_report()
    
    # Print key findings
    print("\n🔍 Key Findings:")
    for finding in insights["key_findings"]:
        print(f"\n• {finding['finding']}")
        for key, value in finding["data"].items():
            print(f"  - {key}: {value}")
    
    # Save complete analysis
    with open('bible_moral_analysis_results.json', 'w') as f:
        json.dump({
            "analysis_data": SAMPLE_BIBLE_ANALYSIS,
            "insights": insights,
            "belief_database": create_belief_database()
        }, f, indent=2)
    
    print("\n✅ Complete analysis saved to bible_moral_analysis_results.json")
    print("\n🎯 The analysis reveals a clear moral evolution from law-based")
    print("   justice in the Old Testament to love-based mercy in the New Testament.")