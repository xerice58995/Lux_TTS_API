import os

import torch

from zipvoice.luxvoice import LuxTTS


class LuxEngine:
    def __init__(self, model_path: str = None):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None

    def load_model(self):
        self.model = LuxTTS("YatharthS/LuxTTS", device=self.device)

    def generate(self, text: str, prompt_audio: str, num_steps: int):
        if self.model is None:
            raise RuntimeError("模型尚未載入")
        encoded_prompt = self.model.encode_prompt(prompt_audio, rms=0.01)
        wav = self.model.generate_speech(text, encoded_prompt, num_steps)
        return wav
