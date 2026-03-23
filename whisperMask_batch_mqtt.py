import deepl
import os
import subprocess
import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import paho.mqtt.client as mqtt

# DeepL setup
auth_key = os.environ["API_KEY"]
deepl_client = deepl.DeepLClient(auth_key)

# MQTT setup
mqtt_client = mqtt.Client()
mqtt_client.connect("localhost", 1883)

SILENCE_THRESHOLD = 500

def record_chunk(duration=2, sample_rate=48000):
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16', device=2)
    sd.wait()
    return audio

def is_silent(audio):
    return np.abs(audio).mean() < SILENCE_THRESHOLD

def save_audio(audio):
    resampled = audio[::3]
    wavfile.write("/tmp/input.wav", 16000, resampled)

def transcribe():
    result = subprocess.run(
        ["/home/swh/whisper.cpp/build/bin/whisper-cli", "-m", "/home/swh/whisper.cpp/models/ggml-tiny.bin", "-f", "/tmp/input.wav", "--no-timestamps", "-nt"],
        capture_output=True, text=True
    )
    return result.stdout.strip()

def translate(sentence: str) -> str:
    result = deepl_client.translate_text(sentence, target_lang="DE", source_lang="EN")
    return result.text

def speak(text: str):
    subprocess.run(["piper", "--model", "/home/swh/piper-voices/de_DE-thorsten-medium.onnx", "--output_file", "/tmp/out.wav"], input=text, text=True)
    mqtt_client.publish("mask/mouth", "ON")
    subprocess.run(["aplay", "-D", "plughw:2,0", "/tmp/out.wav"])
    mqtt_client.publish("mask/mouth", "OFF")

def main():
    print("Starting real-time translation... (Ctrl+C to stop)")
    while True:
        try:
            audio = record_chunk(2)
            
            if is_silent(audio):
                continue
            
            save_audio(audio)
            text = transcribe()
            
            if not text or len(text) < 3 or text.startswith("[") or text.startswith("("):
                continue
                
            print(f"Heard: {text}")
            translated = translate(text)
            print(f"German: {translated}")
            speak(translated)
            
        except KeyboardInterrupt:
            print("\nStopped.")
            break

if __name__ == "__main__":
    main()