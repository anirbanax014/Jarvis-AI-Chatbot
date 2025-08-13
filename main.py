import speech_recognition as sr
import pyttsx3
import subprocess
import webbrowser
import datetime
import threading
import queue
import os

# -------- TTS (single dedicated thread) --------
_engine = pyttsx3.init()
_engine.setProperty("rate", 175)          # speed
# If you want a different voice: pick another index
# voices = _engine.getProperty("voices"); _engine.setProperty("voice", voices[0].id)

_tts_queue = queue.Queue()
_muted = False

def _tts_worker():
    while True:
        text = _tts_queue.get()
        if text is None:
            break
        try:
            if not _muted and text:
                _engine.say(text)
                _engine.runAndWait()
        except Exception as e:
            print(f"[TTS error] {e}")
        finally:
            _tts_queue.task_done()

_tts_thread = threading.Thread(target=_tts_worker, daemon=True)
_tts_thread.start()

def speak(text: str):
    """Thread-safe speak: enqueue text for the single TTS thread."""
    print(f"Jarvis: {text}")
    _tts_queue.put(text)

def set_muted(value: bool):
    """Enable/disable voice output (actions still happen)."""
    global _muted
    _muted = value

# -------- Speech recognition --------
def takeCommand(timeout=4, phrase_time_limit=6) -> str:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.3)
        print("Listening...")
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except Exception as e:
            print(f"[Listen timeout] {e}")
            return ""
    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language="en-in")
        print(f"You said: {query}")
        return query.lower()
    except sr.UnknownValueError:
        print("Didn't catch that.")
        return ""
    except sr.RequestError as e:
        print(f"[Speech service error] {e}")
        return ""

# -------- Commands --------
def process_command(command: str):
    c = command.strip().lower()
    if not c:
        return

    if "open youtube" in c:
        speak("Opening YouTube.")
        webbrowser.open("https://www.youtube.com")

    elif "open google" in c or c == "google":
        speak("Opening Google.")
        webbrowser.open("https://www.google.com")

    elif "open github" in c or c == "github":
        speak("Opening GitHub.")
        webbrowser.open("https://github.com/anirbanax014")
        
    elif "open gta" in c or "launch gta" in c:
        speak("Launching Grand Theft Auto V.")
        gta_path = r"C:\Games\Grand Theft Auto V\Grand Theft Auto V\GTAVLauncher.exe"
        subprocess.Popen(gta_path, shell=True)
        
    elif "open notepad" in c:
        speak("Opening Notepad.")
        os.startfile("notepad.exe")

    elif "open linkedin" in c or c == "linkedin":
        speak("Opening LinkedIn.")
        webbrowser.open("https://www.linkedin.com/in/anirban-das-79841a2b6?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app")

    elif "open instagram" in c or c == "insta":
        speak("Opening Instagram.")
        webbrowser.open("https://www.instagram.com/anirban3306?igsh=MXdiYTR3NWNzNDVwcQ==")
        
    elif "open facebook" in c or c == "facebook":
        speak("Opening Facebook.")
        webbrowser.open("https://www.facebook.com/share/14EP4WsfRgm/")
        
    elif "open my portfolio" in c or "portfolio" in c:
        speak("Opening Your Portfolio.")
        webbrowser.open("https://portfolio-project-xa44.vercel.app")

    elif "time" in c:
        t = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {t}.")

    elif "hello" in c or "hi" in c:
        speak("Hey Roni! I'm here. What should we do?")

    elif "stop" in c or "exit" in c or "quit" in c:
        speak("Shutting down. Bye!")
        shutdown()
        raise SystemExit

    else:
        speak("I didn't understand that. Please say it again.")

def shutdown():
    """Cleanly stop the TTS thread."""
    _tts_queue.put(None)
    try:
        _tts_thread.join(timeout=1)
    except RuntimeError:
        pass
    try:
        _engine.stop()
    except Exception:
        pass

# (Optional) for CLI testing:
if __name__ == "__main__":
    speak("Hello, I'm Jarvis. Say something.")
    while True:
        cmd = takeCommand()
        process_command(cmd)


# To run the project open terminal and run the command "python jarvis_ui.py"
