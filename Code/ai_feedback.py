import google.generativeai as genai
import json

def generate_qualitative_feedback(api_key: str, transcript: str, reference_concept: str) -> dict:
    """
    Calls Gemini API to generate highly structured JSON feedback (Strengths, Weaknesses, Examples, Follow-up).
    """
    if not api_key:
        return {"error": "No API key provided."}
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-3.5-flash')
        
        prompt = f"""
        You are an expert educational AI tutor evaluating a student's explanation of a concept.
        
        Reference Concept: "{reference_concept}"
        Student's Transcript: "{transcript}"
        
        Respond ONLY with a valid JSON object containing the following keys (do not add any markdown blocks or other text):
        - "strengths": A short sentence highlighting what they explained well.
        - "weaknesses": A short sentence on inaccuracies or where they struggled.
        - "missing_concepts": A short sentence listing key theoretical concepts they forgot to mention.
        - "real_world_example": A 1-2 sentence real-world analogy to help them understand the concept better.
        - "follow_up_question": A challenging, thought-provoking question to test their knowledge further (AI Tutor Mode).
        """
        
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean up in case Gemini wraps it in a markdown block
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
            
        return json.loads(text.strip())
    except Exception as e:
        return {"error": f"Error generating feedback: {str(e)}"}
