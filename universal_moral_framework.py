"""
Universal Moral Framework for Religious Text Analysis
Goal: Extract pure moral teachings from religious texts, separated from cultural traditions
"""

import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
import re

@dataclass
class UniversalMoralDimensions:
    """Core moral dimensions that transcend cultural boundaries"""
    
    # Primary moral axes - based on universal human experiences
    DIMENSIONS = {
        # Relationship to Others
        'compassion_vs_harm': {
            'positive': ['love', 'kindness', 'mercy', 'healing', 'comfort', 'embrace', 'feed', 'clothe', 'shelter'],
            'negative': ['hurt', 'harm', 'wound', 'kill', 'destroy', 'hatred', 'cruelty', 'violence']
        },
        
        # Relationship to Truth/Reality
        'truth_vs_deception': {
            'positive': ['truth', 'honest', 'sincere', 'authentic', 'genuine', 'witness', 'testimony'],
            'negative': ['lie', 'deceive', 'false', 'betray', 'mislead', 'illusion', 'delusion']
        },
        
        # Relationship to Resources/Material
        'generosity_vs_greed': {
            'positive': ['give', 'share', 'generous', 'charity', 'provide', 'sustain', 'sacrifice'],
            'negative': ['hoard', 'steal', 'covet', 'greed', 'selfish', 'withhold', 'exploit']
        },
        
        # Relationship to Power
        'service_vs_domination': {
            'positive': ['serve', 'humble', 'lift', 'empower', 'liberate', 'free', 'equality'],
            'negative': ['dominate', 'oppress', 'enslave', 'control', 'subjugate', 'tyranny']
        },
        
        # Relationship to Divine/Transcendent
        'unity_vs_separation': {
            'positive': ['unite', 'connect', 'whole', 'one', 'together', 'commune', 'harmony'],
            'negative': ['divide', 'separate', 'fragment', 'isolate', 'alienate', 'discord']
        },
        
        # Relationship to Self
        'growth_vs_stagnation': {
            'positive': ['grow', 'learn', 'transform', 'awaken', 'enlighten', 'evolve', 'purify'],
            'negative': ['stagnate', 'decay', 'corrupt', 'degrade', 'regress', 'ignorance']
        },
        
        # Relationship to Action
        'courage_vs_cowardice': {
            'positive': ['brave', 'stand', 'speak', 'act', 'defend', 'protect', 'confront'],
            'negative': ['flee', 'hide', 'abandon', 'neglect', 'ignore', 'passive', 'complicit']
        },
        
        # Relationship to Suffering
        'acceptance_vs_resistance': {
            'positive': ['accept', 'peace', 'surrender', 'flow', 'patience', 'endure', 'resilient'],
            'negative': ['resist', 'rage', 'bitter', 'resentment', 'revenge', 'retaliate']
        }
    }

class ReligiousTextProcessor:
    """Process entire religious texts to extract moral essence"""
    
    def __init__(self):
        self.moral_dimensions = UniversalMoralDimensions.DIMENSIONS
        self.cultural_filters = self.create_cultural_filters()
        
    def create_cultural_filters(self):
        """Patterns that indicate cultural/institutional overlay rather than core teaching"""
        return {
            'ritual_specific': [
                r'sabbath day', r'circumcision', r'dietary law', r'ritual purity',
                r'sacrifice.*altar', r'temple.*offering', r'feast of', r'new moon'
            ],
            'cultural_specific': [
                r'head.*cover', r'women.*silent', r'slaves.*obey', r'king.*divine right',
                r'chosen people', r'gentile', r'infidel', r'caste'
            ],
            'institutional': [
                r'priest.*authority', r'church.*tradition', r'religious.*leader',
                r'tithe.*temple', r'ecclesiastical', r'clerical', r'papal'
            ],
            'temporal_specific': [
                r'year of jubilee', r'seventh year', r'ancient.*custom',
                r'according to.*tradition', r'as was.*custom'
            ]
        }
    
    def extract_moral_essence(self, text: str, context: Dict) -> Dict:
        """Extract pure moral teaching from text, filtering cultural overlays"""
        
        # Step 1: Identify if text contains universal moral teaching
        moral_score = self.calculate_moral_content_score(text)
        
        # Step 2: Check for cultural/institutional overlay
        cultural_score = self.calculate_cultural_overlay_score(text)
        
        # Step 3: Extract core moral principle if present
        if moral_score > cultural_score:
            return self.extract_moral_principle(text, context)
        
        return None
    
    def calculate_moral_content_score(self, text: str) -> float:
        """Score how much universal moral content is in the text"""
        score = 0
        text_lower = text.lower()
        
        for dimension, keywords in self.moral_dimensions.items():
            for keyword in keywords['positive'] + keywords['negative']:
                if keyword in text_lower:
                    score += 1
                    
        return score
    
    def calculate_cultural_overlay_score(self, text: str) -> float:
        """Score how much cultural/institutional overlay is present"""
        score = 0
        text_lower = text.lower()
        
        for category, patterns in self.cultural_filters.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    score += 2  # Weight cultural markers more heavily
                    
        return score
    
    def extract_moral_principle(self, text: str, context: Dict) -> Dict:
        """Extract the core moral principle from the text"""
        
        # Calculate position on each moral dimension
        dimension_scores = {}
        text_lower = text.lower()
        
        for dimension, keywords in self.moral_dimensions.items():
            positive_score = sum(1 for word in keywords['positive'] if word in text_lower)
            negative_score = sum(1 for word in keywords['negative'] if word in text_lower)
            
            if positive_score > 0 or negative_score > 0:
                # Score from -1 (negative) to +1 (positive)
                dimension_scores[dimension] = (positive_score - negative_score) / (positive_score + negative_score)
        
        return {
            'text': text,
            'context': context,
            'moral_dimensions': dimension_scores,
            'primary_dimension': max(dimension_scores.items(), key=lambda x: abs(x[1]))[0] if dimension_scores else None
        }

class UniversalMoralMapper:
    """Map entire religious texts to universal moral space"""
    
    def __init__(self):
        self.processor = ReligiousTextProcessor()
        self.moral_space = []
        
    def process_religious_text(self, text_name: str, full_text: str):
        """Process an entire religious text"""
        
        # Split into manageable chunks (verses, paragraphs, etc.)
        chunks = self.intelligent_text_chunking(full_text, text_name)
        
        for chunk in chunks:
            moral_essence = self.processor.extract_moral_essence(
                chunk['text'], 
                {'source': text_name, 'reference': chunk['reference']}
            )
            
            if moral_essence:
                self.moral_space.append(moral_essence)
    
    def intelligent_text_chunking(self, text: str, text_name: str) -> List[Dict]:
        """Intelligently chunk religious text based on its structure"""
        
        chunks = []
        
        if text_name in ['Bible', 'Quran', 'Torah']:
            # Verse-based chunking
            # This is simplified - real implementation would use proper parsing
            verses = re.split(r'\n\d+[:\.]\d*\s*', text)
            for i, verse in enumerate(verses):
                if verse.strip():
                    chunks.append({
                        'text': verse.strip(),
                        'reference': f'verse_{i+1}'
                    })
        
        elif text_name in ['Bhagavad Gita', 'Dhammapada']:
            # Stanza-based chunking
            stanzas = re.split(r'\n\n+', text)
            for i, stanza in enumerate(stanzas):
                if stanza.strip():
                    chunks.append({
                        'text': stanza.strip(),
                        'reference': f'stanza_{i+1}'
                    })
        
        else:
            # Paragraph-based chunking for other texts
            paragraphs = re.split(r'\n\n+', text)
            for i, para in enumerate(paragraphs):
                if para.strip() and len(para) > 50:  # Skip short fragments
                    chunks.append({
                        'text': para.strip(),
                        'reference': f'paragraph_{i+1}'
                    })
        
        return chunks
    
    def create_universal_moral_map(self):
        """Create visualization of universal moral space"""
        
        # Convert moral dimensions to vectors
        vectors = []
        for item in self.moral_space:
            vector = []
            for dimension in UniversalMoralDimensions.DIMENSIONS.keys():
                vector.append(item['moral_dimensions'].get(dimension, 0))
            vectors.append(vector)
        
        return np.array(vectors)
    
    def find_universal_convergences(self):
        """Find where different traditions converge on universal moral truths"""
        
        convergences = {}
        
        # Group by primary moral dimension
        for item in self.moral_space:
            dim = item['primary_dimension']
            if dim not in convergences:
                convergences[dim] = []
            convergences[dim].append(item)
        
        # Find dimensions where multiple traditions agree
        universal_truths = []
        for dimension, items in convergences.items():
            sources = set(item['context']['source'] for item in items)
            if len(sources) >= 2:  # At least 2 different traditions for demo
                universal_truths.append({
                    'dimension': dimension,
                    'traditions': list(sources),
                    'example_texts': [item['text'][:100] + '...' for item in items[:3]]
                })
        
        return universal_truths

# Example usage
if __name__ == "__main__":
    mapper = UniversalMoralMapper()
    
    # In practice, you would load full religious texts here
    # For demo, using sample passages
    sample_passages = {
        'Bible': """Love your enemies and pray for those who persecute you.
        Give to the one who asks you, and do not turn away from the one who wants to borrow.
        The truth will set you free.
        Whatever you did for the least of these, you did for me.""",
        
        'Quran': """Whoever saves a life, it is as if he has saved all mankind.
        Speak truth even if it be against yourself.
        Give of what We have provided you before death comes.
        Do not let hatred of others lead you away from justice.""",
        
        'Bhagavad Gita': """One who sees Me in all beings and all beings in Me is never lost to Me.
        The wise see the same Self in all beings.
        Act without attachment to the fruits of action.
        From anger comes delusion, from delusion loss of memory."""
    }
    
    for source, text in sample_passages.items():
        mapper.process_religious_text(source, text)
    
    # Find universal convergences
    universal_truths = mapper.find_universal_convergences()
    
    print(f"\nTotal moral passages extracted: {len(mapper.moral_space)}")
    print("\nUniversal Moral Convergences Found:")
    if universal_truths:
        for truth in universal_truths:
            print(f"\n{truth['dimension']}:")
            print(f"Agreed by: {', '.join(truth['traditions'])}")
            print("Example texts:")
            for text in truth['example_texts'][:2]:
                print(f"  - {text}")
    else:
        print("(More diverse texts needed to find convergences)")
        
    # Show what was extracted
    print("\nSample of extracted moral principles:")
    for item in mapper.moral_space[:3]:
        print(f"\n{item['context']['source']}: {item['text'][:80]}...")
        print(f"Primary dimension: {item['primary_dimension']}")
        print(f"Moral scores: {item['moral_dimensions']}")