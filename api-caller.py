import deepl
import os


import subprocess

auth_key = os.environ["API_KEY"]
deepl_client = deepl.DeepLClient(auth_key)

# this is macOS specific eval what works on raspberry pi later
def speak(text: str):
    subprocess.run([
        "say",
        "-v", "Anna",   # German female voice
        text
    ])
# Call this method when we have a finished sentence to translate
def translate(sentence) -> str:
    # Specified source and target languages to be more robust 
    result = deepl_client.translate_text(sentence, target_lang="DE", source_lang="EN")
    print(result.text)
    return result.text

def text_to_speech():
    # Placeholder for text-to-speech functionality
    pass

def main():
    # Example usage
    translated_text = translate("Alaa you lazy dog get to work!")
    print(translated_text)
    speak(translated_text)

# ...existing code...

if __name__ == "__main__":
    main()