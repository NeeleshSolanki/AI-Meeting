import os
import torch
import numpy as np
import sounddevice as sd


class MacM3VoiceCloner:
    def __init__(self, voice_sample_path: str):
        self.voice_sample_path = voice_sample_path
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.model = None
        self._load_model()

    def _load_model(self):
        if not os.path.exists(self.voice_sample_path):
            print(f"[Voice Info] Sample not found at '{self.voice_sample_path}'. Using macOS 'Rishi' fallback until you add your .wav file.")
            return
        try:
            from chatterbox.tts import ChatterboxTTS
            print(f"[Voice] Loading Chatterbox Voice Clone on Apple Silicon ({self.device})...")
            self.model = ChatterboxTTS.from_pretrained(device=self.device)
            print("[Voice] Cloned voice ready!")
        except Exception as e:
            print(f"[Voice Warning] Chatterbox load failed ({e}). Falling back to macOS 'say' voice.")
            self.model = None

    def speak(self, text: str, output_device: str = None, avatar_window=None):
        if self.model is not None and os.path.exists(self.voice_sample_path):
            wav = self.model.generate(
                text,
                audio_prompt_path=self.voice_sample_path,
                exaggeration=0.45,
                cfg_weight=0.5,
            )
            audio_np = wav.squeeze().cpu().numpy()
            sample_rate = self.model.sr
            if avatar_window:
                avatar_window.set_speaking(True, audio_np, sample_rate)
            dev_idx = self._find_device_index(output_device, kind="output")
            sd.play(audio_np, samplerate=sample_rate, device=dev_idx)
            sd.wait()
            if avatar_window:
                avatar_window.set_speaking(False)
        else:
            if avatar_window:
                avatar_window.set_speaking(True)
            safe_text = text.replace('"', "'")
            os.system(f'say -v "Rishi" "{safe_text}"')
            if avatar_window:
                avatar_window.set_speaking(False)

    @staticmethod
    def _find_device_index(device_name: str, kind: str = "output"):
        if not device_name:
            return None
        devices = sd.query_devices()
        for idx, dev in enumerate(devices):
            if device_name.lower() in dev["name"].lower():
                if kind == "output" and dev["max_output_channels"] > 0:
                    return idx
                if kind == "input" and dev["max_input_channels"] > 0:
                    return idx
        return None
