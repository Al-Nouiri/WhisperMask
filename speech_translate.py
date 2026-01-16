import deepl
import os
import subprocess
from faster_whisper import WhisperModel
import sounddevice as sd
import numpy as np

# DeepL setup
auth_key = os.environ["API_KEY"]
deepl_client = deepl.DeepLClient(auth_key)

# Whisper setup
model = WhisperModel("base", device="cpu")

def record_chunk(duration=3, sample_rate=16000):
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float32')
    sd.wait()
    return audio.flatten()

def transcribe(audio):
    segments, _ = model.transcribe(audio, language="en")
    text = " ".join([seg.text.strip() for seg in segments])
    return text

def translate(sentence: str) -> str:
    result = deepl_client.translate_text(sentence, target_lang="DE", source_lang="EN")
    print(f"Translated: {result.text}")
    return result.text

def speak(text: str):
    # macOS
    subprocess.run(["say", "-v", "Anna", text])
    # For Pi, replace with piper:
    # subprocess.run(["piper", "--model", "de_DE-thorsten-medium.onnx", "--output_file", "out.wav"])
    # subprocess.run(["aplay", "out.wav"])

def main():
    print("Starting real-time translation... (Ctrl+C to stop)")
    while True:
        try:
            print("\nListening...")
            audio = record_chunk(3)
            
            text = transcribe(audio)
            if text.strip():
                print(f"Heard: {text}")
                translated = translate(text)
                speak(translated)
        except KeyboardInterrupt:
            print("\nStopped.")
            break

if __name__ == "__main__":
    main()
