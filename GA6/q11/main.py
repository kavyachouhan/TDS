import subprocess
import whisper
import os

# === CONFIG ===
VIDEO_URL = "https://youtu.be/NRntuOJu4ok"
OUTPUT_AUDIO = "segment.mp3"
START_TIME = 130.2  # seconds
END_TIME = 364.9    # seconds
TRANSCRIPT_FILE = "transcript.txt"

# --- Step 1: Download the audio segment ---
print("🎧 Downloading segment from YouTube...")
subprocess.run([
    "yt-dlp",
    "-x", "--audio-format", "mp3",
    "--postprocessor-args", f"-ss {START_TIME} -to {END_TIME}",
    "-o", OUTPUT_AUDIO,
    VIDEO_URL
], check=True)

# --- Step 2: Load Whisper model ---
print("🧠 Loading Whisper model (this may take a bit)...")
model = whisper.load_model("small")  # can use "base", "medium", or "large"

# --- Step 3: Transcribe ---
print("✍️ Transcribing audio...")
result = model.transcribe(OUTPUT_AUDIO, language="en")

# --- Step 4: Save transcript ---
with open(TRANSCRIPT_FILE, "w", encoding="utf-8") as f:
    f.write(result["text"].strip())

print("\n✅ Transcription complete!")
print(f"Saved as: {TRANSCRIPT_FILE}")
