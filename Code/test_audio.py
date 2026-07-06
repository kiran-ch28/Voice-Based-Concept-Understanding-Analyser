import soundfile as sf
import numpy as np
from audio_utils import extract_audio_features

# Generate a 1-second dummy WAV file
sr = 22050
t = np.linspace(0, 1, sr)
y = 0.5 * np.sin(2 * np.pi * 440 * t) # 440Hz sine wave

test_file = "test_dummy.wav"
sf.write(test_file, y, sr)

print("Testing audio feature extraction...")
try:
    features = extract_audio_features(test_file)
    print("Success:", features)
except Exception as e:
    print("Error:", str(e))
