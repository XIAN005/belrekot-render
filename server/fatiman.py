"""Fatiman-TTS-v1 from its ONNX export (jsbeaudry/Fatiman-TTS-v1-onnx), on CPU with ONNX Runtime.

A Python port of the Klara phone app's loop (mobile/klara-mobile/src/pocket.ts), with the same files: per chunk
of text, the text conditioner turns token ids into embeddings, which the LM reads on top of the voice's keys and
values; then, frame by frame (12.5 a second), the LM gives a conditioning vector and an end-of-speech logit, one
flow step turns noise into a 32-dim latent, and the Mimi decoder turns the latents into 24 kHz audio.

The LM is the append-only export: it takes each layer's past keys and values at their used length and returns
only the new positions, which the caller appends.
"""
import json
import math
import os
import re

import numpy as np
import onnxruntime as ort
from huggingface_hub import snapshot_download
from tokenizers import Tokenizer

from kreyol_text import normalize

REPO = "jsbeaudry/Fatiman-TTS-v1-onnx"
SAMPLE_RATE = 24000
TEMPERATURE = 0.7            # the reference runtime's default, which the quality checks used
EOS_LOGIT = -4.0
TOKENS_PER_SECOND = 2.2   # marge: une voix plus lente ne doit pas être coupée avant la fin de la phrase
PADDING_SECONDS = 3.0
FRAME_RATE = 12.5
VOICES = ["man3", "female3", "female1", "female2", "man1", "man2", "female4", "female5", "female6"]

# Expanded only right after a number: the "m" in "m ap vini" is a pronoun.
MEASURES = {"kg": "kilogram", "g": "gram", "mg": "miligram", "lb": "liv", "t": "tòn",
            "km": "kilomèt", "m": "mèt", "cm": "santimèt", "mm": "milimèt",
            "l": "lit", "ml": "mililit", "cl": "santilit",
            "h": "èdtan", "min": "minit", "s": "segonn"}
AFTER_NUMBER = re.compile(r"(\d)\s*(" + "|".join(sorted(MEASURES, key=len, reverse=True)) + r")(?![\w])", re.I)
# From the fine-tune's config: characters absent from its training data.
REPLACE = {'"': "", "“": "", "”": "", "„": "", "«": "", "»": "", "’": "'", "‘": "'",
           ":": ",", "(": "", ")": "", "[": "", "]": ""}
# Markdown a chat model may still write: never read aloud.
MARKUP = re.compile(r"[*_#`>|~]+")


def speakable(text):
    """What Klara says, in the form the voice was trained on: units and numbers spelled out, one space."""
    t = MARKUP.sub(" ", text or "")
    t = AFTER_NUMBER.sub(lambda m: f"{m.group(1)} {MEASURES[m.group(2).lower()]}", t)
    return " ".join(normalize(t).split())


def pocket_prompt(text):
    """Pocket's own preparation of one chunk: its character rules, a capital, a final period."""
    t = "".join(REPLACE.get(c, c) for c in text).replace(";", ",")
    t = re.sub(r"[\n\r]", " ", t).replace("  ", " ").strip()
    words = len(t.split())
    if t and t[0] != t[0].upper():
        t = t[0].upper() + t[1:]
    if t and (t[-1].isalnum()):
        t += "."
    return t, (3 if words <= 4 else 1) + 2


class Fatiman:
    def __init__(self, threads=None):
        """Charge le modèle ONNX Fatiman."""
        self.dir = snapshot_download(REPO, allow_patterns=["*.json", "*.f32", "text_conditioner_int8.onnx",
                                                           "flow_lm_main_kv_q4.onnx", "flow_lm_flow_int8.onnx",
                                                           "mimi_decoder_int8.onnx"])
        self.bundle = json.load(open(os.path.join(self.dir, "bundle.json")))
        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        opts.intra_op_num_threads = threads or min(8, os.cpu_count() or 2)
        load = lambda name: ort.InferenceSession(os.path.join(self.dir, name), opts, providers=["CPUExecutionProvider"])
        self.conditioner = load("text_conditioner_int8.onnx")
        self.main = load(self.bundle.get("lm_file", "flow_lm_main_kv_q4.onnx"))
        self.flow = load("flow_lm_flow_int8.onnx")
        self.decoder = load("mimi_decoder_int8.onnx")
        self.main_out = [o.name for o in self.main.get_outputs()]
        self.tokenizer = Tokenizer.from_file(os.path.join(self.dir, "tokenizer.json"))
        self.bos = np.fromfile(os.path.join(self.dir, "bos_before_voice.f32"), np.float32)
        self.kv = self.bundle["kv"]
        self.voices = {name: self._voice(name) for name in VOICES}

    # ---- the LM's keys and values
    def _empty(self):
        """Cache clé/valeur vide du modèle (état de départ avant de générer)."""
        return {f"past_{kv}_{i}": np.zeros((1, 0, self.kv["heads"], self.kv["head_dim"]), np.float32)
                for i in range(self.kv["layers"]) for kv in "kv"}

    def _run_main(self, past, sequence, text):
        """Exécute le modèle principal sur des identifiants de phonèmes."""
        out = dict(zip(self.main_out, self.main.run(None, {"sequence": sequence, "text_embeddings": text, **past})))
        past = {n: np.concatenate([v, out[n.replace("past", "new")]], 1) for n, v in past.items()}
        return out, past

    def _voice(self, name):
        """The LM's keys and values after hearing the voice's clip, made once per voice."""
        meta = json.load(open(os.path.join(self.dir, "voices", "voices.json")))[name]
        dim = self.bundle["conditioning_dim"]
        emb = np.fromfile(os.path.join(self.dir, "voices", meta["file"]), np.float32).reshape(1, -1, dim)
        prompt = np.concatenate([self.bos.reshape(1, 1, dim), emb], 1)     # the fine-tune puts BOS before the voice
        _, past = self._run_main(self._empty(), np.zeros((1, 0, self.bundle["latent_dim"]), np.float32), prompt)
        return past

    # ---- text
    def encode(self, text):
        """Texte -> identifiants."""
        return self.tokenizer.encode(text).ids

    def chunks(self, text):
        """Text -> chunks of at most max_token_per_chunk tokens, split at sentence ends, then commas."""
        limit = self.bundle["max_token_per_chunk"]

        def boundaries(ids, marks):
            """Positions de découpe : début de chaque phrase ou groupe après une marque de ponctuation."""
            at, prev = [0], False
            for i, t in enumerate(ids):
                if t in marks:
                    prev = True
                else:
                    if prev:
                        at.append(i)
                    prev = False
            return at + [len(ids)]

        def segments(ids, at):
            """Liste (nombre de tokens, texte) pour chaque segment entre deux positions de découpe."""
            return [(at[i + 1] - s, self.tokenizer.decode(ids[s:at[i + 1]])) for i, s in enumerate(at[:-1])]

        ids = self.encode(pocket_prompt(text)[0].strip())
        ends, commas = set(self.encode(".!...?")[1:]), set(self.encode(",;:")[1:])
        refined = []
        for count, seg in segments(ids, boundaries(ids, ends)):
            if count <= limit:
                refined.append((count, seg))
                continue
            sub = self.encode(seg.strip())
            parts = segments(sub, boundaries(sub, commas))
            refined += parts if len(parts) > 1 else [(count, seg)]
        out, current, total = [], "", 0
        for count, seg in refined:
            if not current:
                current, total = seg, count
            elif total + count > limit:
                out.append(current.strip())
                current, total = seg, count
            else:
                current, total = f"{current} {seg}", total + count
        if current:
            out.append(current.strip())
        return [c for c in out if c]

    # ---- speech
    def speak(self, text, voice="man3", seed=None):
        """24 kHz float32 audio of `text` read by `voice`."""
        rng = np.random.default_rng(seed)
        L, D = self.bundle["latent_dim"], self.bundle["conditioning_dim"]
        empty_seq, empty_text = np.zeros((1, 0, L), np.float32), np.zeros((1, 0, D), np.float32)
        base = self.voices[voice]
        audio = []
        for chunk in self.chunks(speakable(text)):
            prepared, frames_after_eos = pocket_prompt(chunk)
            ids = self.encode(prepared)
            text_emb = self.conditioner.run(None, {"token_ids": np.array([ids], np.int64)})[0]
            if text_emb.ndim == 2:
                text_emb = text_emb[None]
            _, past = self._run_main(dict(base), empty_seq, text_emb)
            room = self.kv["capacity"] - past["past_k_0"].shape[1]
            limit = min(math.ceil((len(ids) / TOKENS_PER_SECOND + PADDING_SECONDS) * FRAME_RATE), room)
            curr = np.full((1, 1, L), np.nan, np.float32)
            latents, eos_step = [], None
            for step in range(limit):
                out, past = self._run_main(past, curr, empty_text)
                if out["eos_logit"][0][0] > EOS_LOGIT and eos_step is None:
                    eos_step = step
                if eos_step is not None and step >= eos_step + frames_after_eos:
                    break
                x = rng.normal(0.0, math.sqrt(TEMPERATURE), (1, L)).astype(np.float32)
                v = self.flow.run(None, {"c": out["conditioning"], "s": np.zeros((1, 1), np.float32),
                                         "t": np.ones((1, 1), np.float32), "x": x})[0]
                x = x + v                                    # one LSD step: dt = 1
                latents.append(x)
                curr = x.reshape(1, 1, L)
            if latents:
                audio.append(self._decode(np.stack(latents, 1)))
        return np.concatenate(audio) if audio else np.zeros(0, np.float32)

    def _decode(self, latents):
        """Mimi, a few frames per call as it streams on the phone; the state carries across calls."""
        manifest = self.bundle["mimi_state_manifest"]
        state = {}
        for e in manifest:
            dtype = {"int64": np.int64, "bool": np.bool_}.get(e["dtype"], np.float32)
            fill = {"nan": np.nan, "ones": 1}.get(e["fill"], 0)
            state[e["input_name"]] = np.full(e["shape"], fill, dtype)
        names = [o.name for o in self.decoder.get_outputs()]
        pcm = []
        for s in range(0, latents.shape[1], 15):
            out = dict(zip(names, self.decoder.run(None, {"latent": latents[:, s:s + 15], **state})))
            pcm.append(out[names[0]].reshape(-1))
            state = {e["input_name"]: out[e["output_name"]] for e in manifest}
        return np.concatenate(pcm).astype(np.float32)
