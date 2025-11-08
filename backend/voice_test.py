import speech_recognition as sr
import pyttsx3

recognizer = sr.Recognizer()
engine = pyttsx3.init()

def listen_once():
    with sr.Microphone() as source:
        print("🎙️ Speak something (listening for 5 seconds)...")
        audio = recognizer.listen(source, phrase_time_limit=5)
    try:
        text = recognizer.recognize_google(audio)
        print(f"✅ You said: {text}")
        return text
    except Exception as e:
        print(f"⚠️ Could not understand audio: {e}")
        return None

def speak(text):
    print(f"💬 Speaking: {text}")
    engine.say(text)
    engine.runAndWait()

if __name__ == "__main__":
    user_text = listen_once()
    if user_text:
        speak(f"You said: {user_text}")
    else:
        speak("I didn't catch that, please try again.")
