from sentence_transformers import SentenceTransformer, util

def load_semantic_model(model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
    """
    Load the SentenceTransformer model for semantic similarity.
    Using multilingual version to support diverse languages.
    """
    return SentenceTransformer(model_name)

def calculate_similarity(model, user_transcript: str, reference_concept: str) -> float:
    """
    Calculate the cosine similarity between the user's transcript and the reference concept.
    """
    if not user_transcript or not reference_concept:
        return 0.0
        
    embeddings1 = model.encode(user_transcript, convert_to_tensor=True)
    embeddings2 = model.encode(reference_concept, convert_to_tensor=True)
    
    # Compute cosine similarity
    cosine_scores = util.cos_sim(embeddings1, embeddings2)
    return cosine_scores.item()
