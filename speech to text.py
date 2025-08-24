# voice_repeater.py
import time
import pyttsx3
import speech_recognition as sr
from colorama import init, Fore

init(autoreset=True)

# ---------------------------
# TTS (pyttsx3) setup
# ---------------------------
def init_tts(rate: int = 185, volume: float = 1.0, prefer: str | None = None) -> pyttsx3.Engine:
    """
    Initialize Windows SAPI5 TTS. Optionally prefer 'zira' (female) or 'david' (male).
    """
    engine = pyttsx3.init(driverName="sapi5")
    try:
        voices = engine.getProperty("voices") or []
        pick = None
        if prefer:
            pref = prefer.lower()
            for v in voices:
                if v and v.name and pref in v.name.lower():
                    pick = v.id
                    break
        if pick is None and voices:
            # default to first voice
            pick = voices[0].id
        if pick:
            engine.setProperty("voice", pick)
        engine.setProperty("rate", int(rate))
        engine.setProperty("volume", float(volume))
    except Exception as e:
        print(Fore.YELLOW + f"⚠️  TTS config warning: {e}")
    return engine

def speak(engine: pyttsx3.Engine, text: str) -> None:
    if not text.strip():
        return
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(Fore.RED + f"❌ TTS error: {e}")

# ---------------------------
# Mic selection
# ---------------------------
def choose_microphone(recog: sr.Recognizer) -> sr.Microphone:
    print(Fore.CYAN + "\nAvailable microphones:")
    names = sr.Microphone.list_microphone_names() or []
    if not names:
        raise SystemExit("❌ No microphones found. Check Windows Sound settings.")
    for i, name in enumerate(names):
        print(Fore.WHITE + f"[{i}] {name}")
    choice = input(Fore.YELLOW + "Pick mic index (Enter for default): ").strip()
    if choice.isdigit():
        idx = int(choice)
        if idx < 0 or idx >= len(names):
            print(Fore.YELLOW + "Invalid index. Using default mic.")
            return sr.Microphone()
        return sr.Microphone(device_index=idx)
    return sr.Microphone()

# ---------------------------
# Live repeater
# ---------------------------
def main():
    print(Fore.CYAN + "\n🎧 Real-Time Voice Repeater (say something; I’ll speak it back)")
    print(Fore.YELLOW + "Say 'exit', 'quit', or 'stop' to end.\n")

    # Init
    r = sr.Recognizer()
    r.energy_threshold = 300  # baseline; will be auto-calibrated
    r.pause_threshold = 0.6   # gap of silence to consider phrase ended
    r.non_speaking_duration = 0.3
    r.dynamic_energy_threshold = True

    engine = init_tts(rate=185, volume=1.0, prefer=None)

    # Mic selection & ambient calibration
    with choose_microphone(r) as mic:
        print(Fore.GREEN + "🎙️  Calibrating to ambient noise... (1 sec)")
        try:
            r.adjust_for_ambient_noise(mic, duration=1.0)
        except Exception as e:
            print(Fore.YELLOW + f"⚠️  Could not calibrate mic: {e}")

        # Startup line so you hear something immediately
        speak(engine, "Voice repeater ready.")

        # Main loop
        while True:
            try:
                print(Fore.MAGENTA + "🎤 Listening...")
                # phrase_time_limit keeps phrases short so it responds quickly
                audio = r.listen(mic, timeout=None, phrase_time_limit=6)
                print(Fore.BLUE + "🧠 Recognizing...")
                try:
                    text = r.recognize_google(audio)
                except sr.UnknownValueError:
                    print(Fore.YELLOW + "🤷 I couldn't understand. Try again.")
                    continue
                except sr.RequestError as e:
                    print(Fore.RED + f"❌ Speech API error: {e}")
                    # small backoff
                    time.sleep(0.8)
                    continue

                msg = text.strip()
                if not msg:
                    continue

                print(Fore.WHITE + f"🗣️  You said: {msg}")

                # voice commands to exit
                if msg.lower() in ("exit", "quit", "stop", "stop listening"):
                    speak(engine, "Goodbye.")
                    print(Fore.CYAN + "👋 Exiting.")
                    break

                # Speak it back
                speak(engine, msg)

            except KeyboardInterrupt:
                print("\n" + Fore.CYAN + "👋 Interrupted. Bye!")
                break
            except Exception as e:
                print(Fore.RED + f"❌ Error: {e}")
                # brief pause to avoid tight loop on repeated errors
                time.sleep(0.5)

if __name__ == "__main__":
    main()

