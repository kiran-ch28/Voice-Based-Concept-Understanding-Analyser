import whisper
import warnings
import librosa

# Suppress warnings from whisper/torch if any
warnings.filterwarnings("ignore")

def load_whisper_model(model_name: str = "base"):
    """
    Load the Whisper model.
    Options: tiny, base, small, medium, large
    """
    return whisper.load_model(model_name)

def transcribe_audio(model, file_path: str, language: str = "en") -> str:
    """
    Transcribe the given audio file using the provided Whisper model.
    Loads audio with librosa to avoid Whisper's internal ffmpeg subprocess call.
    """
    # Whisper expects 16kHz audio
    audio_array, _ = librosa.load(file_path, sr=16000)
    result = model.transcribe(audio_array, language=language)
    return result["text"].strip()
