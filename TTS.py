# tts_interactive.py
import random
import pyttsx3
from colorama import init, Fore

init(autoreset=True)

SAMPLES = [
    "This is AI speaking!",
    "Welcome to the future!",
    "Hello! Your voice lab is ready.",
    "Today is a great day to build something new.",
]

def init_tts(rate: int = 185, volume: float = 1.0, prefer: str | None = None) -> pyttsx3.Engine:
    # Force Windows SAPI5 driver
    engine = pyttsx3.init(driverName="sapi5")
    try:
        voices = engine.getProperty("voices") or []
        pick = None
        if prefer:  # e.g., "zira" or "david"
            for v in voices:
                if v and v.name and prefer.lower() in v.name.lower():
                    pick = v.id
                    break
        if pick is None and voices:
            pick = voices[0].id
        if pick:
            engine.setProperty("voice", pick)
        engine.setProperty("rate", int(rate))
        engine.setProperty("volume", float(volume))
    except Exception as e:
        print(Fore.YELLOW + f"⚠️ Voice config warning: {e}")
    return engine

def list_voices(engine: pyttsx3.Engine):
    print(Fore.CYAN + "\nAvailable voices:")
    for i, v in enumerate(engine.getProperty("voices") or []):
        print(Fore.WHITE + f"[{i}] name={v.name!r} id={v.id!r}")
    print()

def set_voice(engine: pyttsx3.Engine, idx: int):
    voices = engine.getProperty("voices") or []
    if not (0 <= idx < len(voices)):
        print(Fore.RED + "Invalid index. Use 'voices' to see options.")
        return
    engine.setProperty("voice", voices[idx].id)
    print(Fore.GREEN + f"✅ Selected voice: {voices[idx].name!r}")
    engine.say("Voice selected.")
    engine.runAndWait()

def speak(engine: pyttsx3.Engine, text: str):
    if not text.strip():
        return
    engine.say(text)
    engine.runAndWait()

def main():
    print(Fore.CYAN + "\n🗣️  Simple TTS (type and press Enter)")
    print(Fore.YELLOW + "Commands: 'sample', 'voices', 'voice N', 'rate N', 'vol X', 'exit'\n")
    engine = init_tts(rate=185, volume=1.0)
    # startup beep
    speak(engine, "Text to speech ready.")

    while True:
        try:
            s = input(Fore.MAGENTA + "You: " + Fore.WHITE).strip()
        except (KeyboardInterrupt, EOFError):
            print("\n" + Fore.CYAN + "Bye!")
            break

        if not s:
            continue
        low = s.lower()

        if low in ("exit", "quit", "q"):
            print(Fore.CYAN + "Bye!")
            break
        if low == "sample":
            speak(engine, random.choice(SAMPLES))
            continue
        if low == "voices":
            list_voices(engine)
            continue
        if low.startswith("voice "):
            try:
                set_voice(engine, int(low.split()[1]))
            except Exception:
                print(Fore.RED + "Usage: voice 0")
            continue
        if low.startswith("rate "):
            try:
                r = int(low.split()[1]); engine.setProperty("rate", r)
                print(Fore.GREEN + f"✅ Rate {r}"); speak(engine, f"Rate set to {r}.")
            except Exception:
                print(Fore.RED + "Usage: rate 185")
            continue
        if low.startswith("vol "):
            try:
                v = float(low.split()[1]); v = max(0.0, min(1.0, v))
                engine.setProperty("volume", v)
                print(Fore.GREEN + f"✅ Volume {v}"); speak(engine, "Volume set.")
            except Exception:
                print(Fore.RED + "Usage: vol 0.0-1.0")
            continue

        # Normal text
        speak(engine, s)

if __name__ == "__main__":
    main()
