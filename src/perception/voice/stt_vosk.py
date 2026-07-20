# src/perception/voice/stt_vosk.py
"""Speech‑to‑text implementation using the Vosk offline recognizer.
Place the Vosk model folder (e.g. ``vosk-model-small-en-us-0.15``) in
``D:/AlfredData/models/voice/vosk/`` and set ``model_path`` accordingly.
The ``VoskRecognizer`` class streams audio from the default microphone and
yields transcribed text strings.
"""

import queue
import threading
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import json
from pathlib import Path
from typing import Callable, Optional

class VoskRecognizer:
    def __init__(self, model_path: Path = Path(r"D:/AlfredData/models/voice/vosk/vosk-model-small-en-us-0.15"), sample_rate: int = 16000):
        if not model_path.is_dir():
            raise FileNotFoundError(f"Vosk model directory not found at {model_path}")
        self.model = Model(str(model_path))
        self.sample_rate = sample_rate
        self.recognizer = KaldiRecognizer(self.model, self.sample_rate)
        self.audio_queue = queue.Queue()
        self.running = threading.Event()
        self.running.set()
        self.thread = threading.Thread(target=self._process_loop, daemon=True)
        self.callback: Optional[Callable[[str], None]] = None

    def start(self, callback: Optional[Callable[[str], None]] = None):
        """Start microphone streaming. ``callback`` receives each finalized transcript."""
        self.callback = callback
        sd.default.samplerate = self.sample_rate
        sd.default.channels = 1
        self.stream = sd.InputStream(callback=self._audio_callback)
        self.stream.start()
        self.thread.start()

    def stop(self):
        self.running.clear()
        self.stream.stop()
        self.stream.close()
        self.thread.join()

    def _audio_callback(self, indata, frames, time_info, status):
        self.audio_queue.put(bytes(indata))

    def _process_loop(self):
        while self.running.is_set():
            try:
                data = self.audio_queue.get(timeout=0.1)
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "")
                    if text and self.callback:
                        self.callback(text)
                else:
                    # Partial result can be processed if needed
                    pass
            except queue.Empty:
                continue

if __name__ == "__main__":
    recognizer = VoskRecognizer()
    recognizer.start(lambda txt: print(f"[Vosk] {txt}"))
    try:
        while True:
            pass
    except KeyboardInterrupt:
        recognizer.stop()
