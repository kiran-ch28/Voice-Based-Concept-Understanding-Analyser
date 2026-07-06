def evaluate_understanding(similarity: float, filler_ratio: float, audio: dict) -> dict:
    """
    Evaluates the final understanding score based on exact bucket thresholds.
    Returns detailed breakdown for Explainable AI.
    """
    if similarity > 1.0:
        similarity = similarity / 100.0
        
    semantic_points = 50 if similarity > 0.7 else 30 if similarity > 0.4 else 10
    fluency_points = 20 if filler_ratio < 0.05 else 10
    pause_points = 15 if audio.get("pause_ratio", 0) < 0.25 else 5
    energy_points = 15 if audio.get("mean_rms", 0) > 0.01 else 5
    
    score = semantic_points + fluency_points + pause_points + energy_points
    
    if score >= 80:
        classification = "Strong Understanding"
        color_hex = "#2ecc71"
    elif score >= 50:
        classification = "Moderate Understanding"
        color_hex = "#f39c12"
    else:
        classification = "Poor Understanding"
        color_hex = "#e74c3c"
        
    # Voice Quality Score (Priority 14)
    rms = audio.get("mean_rms", 0)
    pause = audio.get("pause_ratio", 0)
    if rms > 0.02 and pause < 0.2:
        voice_quality = "Excellent"
    elif rms > 0.01 and pause < 0.3:
        voice_quality = "Good"
    else:
        voice_quality = "Needs Improvement"
        
    return {
        "final_score": score,
        "classification": classification,
        "color_hex": color_hex,
        "semantic_score": similarity * 100,
        "breakdown": {
            "Semantic Match": f"{semantic_points}/50",
            "Speech Fluency": f"{fluency_points}/20",
            "Pacing (Pauses)": f"{pause_points}/15",
            "Energy & Volume": f"{energy_points}/15"
        },
        "voice_quality": voice_quality
    }
