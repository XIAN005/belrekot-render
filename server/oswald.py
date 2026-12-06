"""Oswald (Qwen3-ASR 0.6B fine-tuned on Kreyòl) with transformers, V2 by default and V1 to compare.

The assistant turn is prefilled with the language tag, as the model card shows: the processor's own language
argument checks the base model's 30 names and rejects "Haitian Creole", the language this model adds. Audio
longer than the model's comfortable window is cut at the quietest point near every 25 s.

V2 writes numbers as digits (dates, prices, times, phone numbers, percentages); V1 writes them in words. On rare
clips V2 repeats a phrase until the token limit, so the limit follows the clip's length and a phrase repeated more
than three times in a row is kept once, as its model card advises.
"""
import numpy as np
import torch
from transformers import AutoProcessor, Qwen3ASRForConditionalGeneration

V1 = "jsbeaudry/Oswald-ASR-0.6-V1"
V2 = "jsbeaudry/Oswald-ASR-0.6-V2"
SR = 16000
WINDOW_S = 25.0
MAX_S = 120.0
TOKENS_PER_S = 10        # Kreyòl read speech is about 5 tokens a second; twice that never cuts a real transcript


def drop_repeats(text, most=3):
    """Keep one copy of any run of 1-8 words repeated more than `most` times in a row."""
    words = text.split()
    for n in range(1, 9):
        out, i = [], 0
        while i < len(words):
            run = 1
            while words[i:i + n] == words[i + run * n:i + (run + 1) * n] and len(words[i:i + n]) == n:
                run += 1
            if run > most:
                out += words[i:i + n]
                i += run * n
            else:
                out.append(words[i])
                i += 1
        words = out
    return " ".join(words)


class Oswald:
    def __init__(self, repo=V2, device="cuda", dtype=torch.bfloat16):
        """Charge Oswald (ASR créole, ONNX)."""
        self.processor = AutoProcessor.from_pretrained(repo)
        self.model = Qwen3ASRForConditionalGeneration.from_pretrained(repo, dtype=dtype).to(device).eval()

    @staticmethod
    def pieces(audio):
        """Cut at the quietest 100 ms within the last 5 s of each 25 s window."""
        out, start, n = [], 0, len(audio)
        while n - start > WINDOW_S * SR:
            lo, hi = start + int((WINDOW_S - 5) * SR), start + int(WINDOW_S * SR)
            frame = SR // 10
            energy = [np.abs(audio[i:i + frame]).mean() for i in range(lo, hi - frame, frame // 2)]
            cut = lo + int(np.argmin(energy)) * (frame // 2) + frame // 2
            out.append(audio[start:cut])
            start = cut
        out.append(audio[start:])
        return [p for p in out if len(p) > SR // 10]

    @torch.inference_mode()
    def transcribe(self, audio):
        """Text of 16 kHz mono float audio."""
        texts = []
        for piece in self.pieces(audio[: int(MAX_S * SR)]):
            conversation = [[
                {"role": "user", "content": [{"type": "audio", "audio": piece}]},
                {"role": "assistant", "content": [{"type": "text", "text": "language Haitian Creole<asr_text>"}]},
            ]]
            inputs = self.processor.apply_chat_template(conversation, tokenize=True, return_dict=True,
                                                        continue_final_message=True)
            inputs = inputs.to(self.model.device, self.model.dtype)
            limit = min(256, 16 + int(TOKENS_PER_S * len(piece) / SR))
            ids = self.model.generate(**inputs, max_new_tokens=limit, num_beams=4, do_sample=False)
            text = self.processor.decode(ids[:, inputs["input_ids"].shape[1]:], return_format="transcription_only")[0]
            texts.append(drop_repeats(text.strip()))
        return " ".join(t for t in texts if t)
