import numpy as np
import wave
import os

def save_wav(path, data, fs=48000):
    """Salva WAV mono 16-bit com stdlib."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    d = np.clip(data, -1, 1)
    d_int16 = (d * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(fs)
        wf.writeframes(d_int16.tobytes())

def try_play(data, fs=48000):
    """Toca o som se 'sounddevice' estiver disponível; caso contrário, ignora."""
    try:
        import sounddevice as sd
        sd.play(data, fs, blocking=True)
        return True
    except Exception:
        return False
