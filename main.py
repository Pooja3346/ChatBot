import sounddevice as sd
import numpy as np
import speech_recognition as sr
import pyttsx3
import google.generativeai as genai
from scipy.io.wavfile import write
import tempfile
import os

# 🔐 Gemini Setup
genai.configure(api_key="AIzaSyBlZa3uKkR9aPGDaeZn-jnhL880Ko-6y2c")
model = genai.GenerativeModel("gemini-2.5-flash")

# 🔊 Voice Engine
engine = pyttsx3.init()
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

recognizer = sr.Recognizer()

# 🎤 Auto-select default mic (fix issue)
try:
    devices = sd.query_devices()
    sd.default.device = sd.default.device  # keep default
    print("🎤 Using default mic:", sd.default.device)
except Exception as e:
    print("Mic error:", e)


# 🔊 Speak
def speak(text):
    print("Bot:", text)
    engine.say(text)
    engine.runAndWait()


# 🎤 Record Audio (Improved)
def record_audio(duration=6, fs=16000):
    print("🎤 Listening... (start speaking after 1 sec)")

    try:
        sd.sleep(1000)  # small delay before recording

        audio = sd.rec(
            int(duration * fs),
            samplerate=fs,
            channels=1,
            dtype='int16',
            blocking=True
        )

        # 🔊 Debug playback (uncomment if needed)
        # sd.play(audio, fs)
        # sd.wait()

        return audio, fs

    except Exception as e:
        print("❌ Recording Error:", e)
        return None, None


# 🧠 Listen + Convert
def listen():
    try:
        audio_data, fs = record_audio()

        if audio_data is None:
            return ""

        # Save temp WAV
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
            write(f.name, fs, audio_data)
            temp_filename = f.name

        with sr.AudioFile(temp_filename) as source:
            recognizer.energy_threshold = 300  # adjust sensitivity
            recognizer.dynamic_energy_threshold = True

            audio = recognizer.record(source)

        os.remove(temp_filename)

        text = recognizer.recognize_google(audio, language="en-IN")
        print("You:", text)

        return text.lower()

    except sr.UnknownValueError:
        print("❌ Could not understand audio (speak louder & clearer)")
        return ""

    except sr.RequestError as e:
        print("🌐 API Error:", e)
        return ""

    except Exception as e:
        print("❌ Error:", e)
        return ""


# 🚀 Start Assistant
speak("Hello Aryan, I am your AI voice assistant. How can I help you?")

while True:
    user_input = listen()

    if user_input == "":
        continue

    if "exit" in user_input or "stop" in user_input:
        speak("Goodbye Aryan")
        break

    try:
        print("🤖 Thinking...")

        response = model.generate_content(user_input)

        reply = getattr(response, "text", None)
        if not reply:
            reply = "Sorry, I didn't understand that."

        speak(reply)

    except Exception as e:
        print("❌ Gemini Error:", e)
        speak("Sorry, something went wrong.")