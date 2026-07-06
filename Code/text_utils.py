import nltk
from rake_nltk import Rake

# Ensure stopwords are available
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

def extract_and_match_keywords(reference: str, transcript: str, max_keywords: int = 6) -> dict:
    """
    Extracts key concepts from the reference and checks if they exist in the transcript.
    Returns a dict mapping keyword -> True (if matched) or False (if missed).
    """
    r = Rake(min_length=1, max_length=2)
    r.extract_keywords_from_text(reference)
    
    # Get top keywords
    keywords = r.get_ranked_phrases()[:max_keywords]
    
    transcript_lower = transcript.lower()
    results = {}
    
    for kw in keywords:
        # Check if keyword exists in transcript
        results[kw.title()] = kw.lower() in transcript_lower
        
    return results
