import speech_recognition as sr
from pydub import AudioSegment
import os
import logging

logger = logging.getLogger(__name__)


def convert_ogg_to_wav(ogg_path: str) -> str:
    wav_path = ogg_path.replace(".ogg", ".wav")
    audio = AudioSegment.from_ogg(ogg_path)
    audio.export(wav_path, format="wav")
    return wav_path


def transcribe_voice(file_path: str) -> str:
    recognizer = sr.Recognizer()
    try:
        wav_path = convert_ogg_to_wav(file_path)
        with sr.AudioFile(wav_path) as source:
            audio = recognizer.record(source)
        os.remove(wav_path)
        text = recognizer.recognize_google(audio, language="ru-RU")
        return text
    except sr.UnknownValueError:
        logger.warning("Речь не распознана")
        return ""
    except Exception as e:
        logger.error(f"Ошибка распознавания: {e}")
        return ""
