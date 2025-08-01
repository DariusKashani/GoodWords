"""
Example of how to use real embeddings for moral dimension analysis
"""

from sentence_transformers import SentenceTransformer
import openai
from goodWords import MoralMappingFramework

# Option 1: Using Sentence-BERT for embeddings
def use_sentence_transformers(mapper):
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    embeddings = []
    for passage in mapper.passages:
        # Get embedding for the actual text
        embedding = model.encode(passage.text)
        passage.embedding = embedding
        embeddings.append(embedding)
    
    mapper.embeddings_matrix = np.array(embeddings)
    return mapper

# Option 2: Using OpenAI embeddings
def use_openai_embeddings(mapper, api_key):
    openai.api_key = api_key
    
    embeddings = []
    for passage in mapper.passages:
        response = openai.Embedding.create(
            input=passage.text,
            model="text-embedding-ada-002"
        )
        embedding = response['data'][0]['embedding']
        passage.embedding = np.array(embedding)
        embeddings.append(embedding)
    
    mapper.embeddings_matrix = np.array(embeddings)
    return mapper

# Option 3: Create moral-specific embeddings
def create_moral_embeddings(mapper):
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Define moral dimension anchors
    moral_anchors = {
        'compassion': "showing love, kindness, mercy, and care for others",
        'justice': "fairness, righteousness, equality, and moral law",
        'wisdom': "understanding, knowledge, insight, and enlightenment",
        'courage': "bravery, standing up for what's right, moral strength",
        'temperance': "self-control, moderation, discipline",
        'transcendence': "connection to the divine, spiritual growth, purpose"
    }
    
    # Get embeddings for anchors
    anchor_embeddings = {k: model.encode(v) for k, v in moral_anchors.items()}
    
    # For each passage, create a moral profile
    for passage in mapper.passages:
        text_embedding = model.encode(passage.text)
        
        # Calculate similarity to each moral dimension
        moral_profile = []
        for anchor_name, anchor_emb in anchor_embeddings.items():
            similarity = np.dot(text_embedding, anchor_emb) / (
                np.linalg.norm(text_embedding) * np.linalg.norm(anchor_emb)
            )
            moral_profile.append(similarity)
        
        # Combine text embedding with moral profile
        combined_embedding = np.concatenate([text_embedding, moral_profile])
        passage.embedding = combined_embedding
    
    return mapper