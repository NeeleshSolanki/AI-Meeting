import time
import numpy as np
import sounddevice as sd


def record_until_silence(
    sample_rate: int = 16000,
    silence_threshold: float = 0.015,
    silence_duration: float = 1.3,
    max_duration: float = 20.0,
    input_device_name: str = None,
    state=None,
) -> np.ndarray:
    device_idx = None
    if input_device_name:
        for idx, dev in enumerate(sd.query_devices()):
            if input_device_name.lower() in dev["name"].lower() and dev["max_input_channels"] > 0:
                device_idx = idx
                break

    chunk_duration = 0.2
    chunk_samples = int(sample_rate * chunk_duration)
    recorded_chunks = []
    speech_started = False
    silence_time = 0.0
    start_time = time.time()

    with sd.InputStream(samplerate=sample_rate, channels=1, dtype="float32", device=device_idx) as stream:
        while True:
            if state and state.is_paused:
                time.sleep(0.25)
                continue

            chunk, _ = stream.read(chunk_samples)
            rms = float(np.sqrt(np.mean(chunk ** 2)))

            if rms > silence_threshold:
                speech_started = True
                silence_time = 0.0
                recorded_chunks.append(chunk.copy())
            elif speech_started:
                silence_time += chunk_duration
                recorded_chunks.append(chunk.copy())
                if silence_time >= silence_duration:
                    break

            if time.time() - start_time > max_duration:
                break

    if not recorded_chunks:
        return np.array([], dtype=np.float32)
    return np.concatenate(recorded_chunks, axis=0).flatten()
