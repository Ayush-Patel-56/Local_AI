import speech_recognition as sr
import pyttsx3

recognizer = sr.Recognizer()
engine = pyttsx3.init()

def listen_once() -> str:
    """
    Captures one phrase from the user's microphone and returns text.
    """
    with sr.Microphone() as source:
        print("🎙️ Listening... Speak now.")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source, phrase_time_limit=7)

    try:
        text = recognizer.recognize_google(audio)
        print(f"🗣️ You said: {text}")
        return text
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        return "⚠️ Speech recognition not available offline."

def speak(text: str):
    """
    Speaks a string out loud.
    """
    print(f"💬 AI says: {text}")
    engine.say(text)
    engine.runAndWait()
