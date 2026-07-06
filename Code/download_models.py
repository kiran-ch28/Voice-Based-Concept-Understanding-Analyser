import whisper
from sentence_transformers import SentenceTransformer

print("Downloading Whisper model...")
whisper.load_model("base")
print("Whisper model downloaded successfully.")

print("Downloading Sentence-BERT model...")
SentenceTransformer('all-MiniLM-L6-v2')
print("Sentence-BERT model downloaded successfully.")
