# src/perception/voice/emotion_classifier.py
"""Emotion classifier for spoken audio using a TensorFlow‑Lite model.
The model should be placed at ``D:/AlfredData/models/voice/emotion.tflite``.
It expects a 1‑second 16 kHz mono PCM waveform and outputs a probability
distribution over a fixed set of emotions, e.g. ``["neutral", "happy",
"sad", "angry", "surprised"]``.
"""

import numpy as np
import tensorflow as tf
from pathlib import Path
from typing import List, Tuple

class EmotionClassifier:
    def __init__(self, model_path: Path = Path(r"D:/AlfredData/models/voice/emotion.tflite"),
                 emotions: List[str] = None):
        if not model_path.is_file():
            raise FileNotFoundError(f"Emotion model not found at {model_path}")
        self.interpreter = tf.lite.Interpreter(model_path=str(model_path))
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.emotions = emotions or ["neutral", "happy", "sad", "angry", "surprised"]

    def predict(self, audio_waveform: np.ndarray) -> Tuple[str, float]:
        """Run inference on a 1‑second audio slice.
        Returns a tuple ``(emotion, confidence)``.
        """
        # Ensure correct shape (1, 16000, 1)
        if audio_waveform.ndim != 1 or audio_waveform.shape[0] != 16000:
            raise ValueError("Audio waveform must be a 1‑D array with 16000 samples (1 s at 16 kHz)")
        # Normalise to [-1, 1]
        audio_norm = audio_waveform / np.max(np.abs(audio_waveform) + 1e-9)
        input_data = np.expand_dims(audio_norm, axis=(0, -1)).astype(np.float32)
        self.interpreter.set_tensor(self.input_details[0]['index'], input_data)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]['index']).squeeze()
        # Softmax if not already probabilities
        if output.ndim == 1 and np.sum(output) != 1.0:
            exp_vals = np.exp(output - np.max(output))
            probs = exp_vals / np.sum(exp_vals)
        else:
            probs = output
        idx = int(np.argmax(probs))
        return self.emotions[idx], float(probs[idx])

if __name__ == "__main__":
    # Demo stub – generate a dummy silent waveform
    dummy = np.zeros(16000, dtype=np.float32)
    classifier = EmotionClassifier()
    emo, conf = classifier.predict(dummy)
    print(f"Detected emotion: {emo} ({conf:.2%})")
