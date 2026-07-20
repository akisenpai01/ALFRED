# src/perception/voice/wake_word.py
"""Wake‑word detection using a small TensorFlow‑Lite CNN‑RNN model.
The model file ``wake_word.tflite`` should be placed in ``D:/AlfredData/models/voice/``.
The class ``WakeWordDetector`` streams audio from the default microphone,
processes 16 kHz PCM frames and yields ``True`` when the wake‑word "Alfred"
is detected.
"""

import numpy as np
import sounddevice as sd
import tensorflow as tf
import queue
import threading
import time
from pathlib import Path
from typing import Callable, Optional

class WakeWordDetector:
    def __init__(self, model_path: Path = Path(r"D:/AlfredData/models/voice/wake_word.tflite"), sensitivity: float = 0.5):
        if not model_path.is_file():
            raise FileNotFoundError(f"Wake‑word model not found at {model_path}")
        self.interpreter = tf.lite.Interpreter(model_path=str(model_path))
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.sensitivity = sensitivity
        self.audio_queue = queue.Queue()
        self.running = threading.Event()
        self.running.set()
        self.thread = threading.Thread(target=self._process_loop, daemon=True)
        self.callback: Optional[Callable[[], None]] = None

    def start(self, callback: Optional[Callable[[], None]] = None):
        """Start microphone streaming. ``callback`` is called when the wake‑word is detected."""
        self.callback = callback
        sd.default.samplerate = 16000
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
        self.audio_queue.put(indata.copy())

    def _process_loop(self):
        buffer = np.empty((0, 1), dtype=np.float32)
        while self.running.is_set():
            try:
                chunk = self.audio_queue.get(timeout=0.1)
                buffer = np.concatenate((buffer, chunk), axis=0)
                while buffer.shape[0] >= 16000:
                    window = buffer[:16000]
                    buffer = buffer[16000:]
                    self._run_inference(window)
            except queue.Empty:
                continue

    def _run_inference(self, audio_window: np.ndarray):
        audio_norm = audio_window / np.max(np.abs(audio_window))
        input_data = np.expand_dims(audio_norm, axis=0).astype(np.float32)
        self.interpreter.set_tensor(self.input_details[0]['index'], input_data)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]['index'])
        prob = float(output.squeeze())
        if prob >= self.sensitivity and self.callback:
            self.callback()

if __name__ == "__main__":
    detector = WakeWordDetector()
    detector.start(lambda: print("[WakeWord] Detected!"))
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        detector.stop()
