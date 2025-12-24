from gtts import gTTS
import tempfile

def speak(text: str) -> str:
    tts = gTTS(text=text, lang="en")
    file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(file.name)
    return file.name
