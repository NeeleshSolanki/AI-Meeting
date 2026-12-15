import os
import tempfile
import soundfile as sf
import numpy as np
from groq import Groq


class HinglishTranscriber:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    def transcribe_audio(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
            sf.write(tmp_path, audio_data, sample_rate)

        try:
            with open(tmp_path, "rb") as audio_file:
                transcription = self.client.audio.transcriptions.create(
                    file=(os.path.basename(tmp_path), audio_file.read()),
                    model="whisper-large-v3-turbo",
                    prompt="Natural Hinglish meeting conversation mixing Hindi and English in Roman script. Accha, haan, basically, project update, budget, timeline.",
                    response_format="text",
                )
            return str(transcription).strip()
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
