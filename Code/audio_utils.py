import librosa
import numpy as np

def extract_audio_features(file_path: str):
    """
    Extract audio features such as RMS energy and pause ratio.
    """
    # Load audio file
    y, sr = librosa.load(file_path, sr=None)
    
    # Calculate RMS energy
    rms = librosa.feature.rms(y=y)
    mean_rms = np.mean(rms)
    
    # Calculate pause ratio (simple heuristic based on energy threshold)
    # Using a threshold of 10% of the max RMS to define silence/pauses
    threshold = 0.1 * np.max(rms)
    pauses = rms < threshold
    pause_ratio = np.sum(pauses) / len(rms[0])
    
    duration = librosa.get_duration(y=y, sr=sr)
    
    # Priority 10: Audio Timeline (Visual blocks)
    timeline_html = ""
    try:
        intervals = librosa.effects.split(y, top_db=20)
        intervals_sec = intervals / sr
        last_end = 0
        
        for start, end in intervals_sec:
            pause_dur = start - last_end
            if pause_dur > 0.5:
                blocks = int(min(pause_dur * 2, 10))
                timeline_html += f"<div style='margin-bottom: 8px;'><span>Pause ({pause_dur:.1f}s)</span><br><span style='color: #e74c3c;'>{'█' * max(1, blocks)}</span></div>"
                
            speak_dur = end - start
            if speak_dur > 0.5:
                blocks = int(min(speak_dur * 2, 20))
                timeline_html += f"<div style='margin-bottom: 8px;'><span>Speaking ({speak_dur:.1f}s)</span><br><span style='color: #2ecc71;'>{'█' * max(1, blocks)}</span></div>"
                
            last_end = end
    except Exception as e:
        timeline_html = "Timeline unavailable."

    return {
        "mean_rms": mean_rms,
        "pause_ratio": pause_ratio,
        "duration": duration,
        "timeline_html": timeline_html,
        "y": y,
        "sr": sr
    }

def count_filler_words(transcript: str) -> dict:
    """
    Count occurrences of common filler words in the transcript.
    """
    fillers = ['um', 'uh', 'like', 'you know', 'so', 'actually', 'basically']
    transcript_lower = transcript.lower()
    
    counts = {}
    total_fillers = 0
    words = transcript_lower.split()
    total_words = len(words)
    
    for filler in fillers:
        count = transcript_lower.count(filler)
        if count > 0:
            counts[filler] = count
            total_fillers += count
            
    filler_ratio = total_fillers / total_words if total_words > 0 else 0
    
    return {
        "counts": counts,
        "total_fillers": total_fillers,
        "filler_ratio": filler_ratio
    }
