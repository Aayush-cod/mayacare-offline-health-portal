import io
import subprocess
from functools import lru_cache
from app import config


@lru_cache(maxsize=1)
def load():
    """Load on first use, so the app starts without using Whisper's memory."""
    import torch
    from peft import PeftModel
    from transformers import WhisperForConditionalGeneration, WhisperProcessor

    processor = WhisperProcessor.from_pretrained(config.ASR_ADAPTER, local_files_only=True)
    base = WhisperForConditionalGeneration.from_pretrained(config.ASR_BASE, local_files_only=True)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    return processor, PeftModel.from_pretrained(base, config.ASR_ADAPTER).eval().to(device), device


def transcribe(audio: bytes) -> str:
    import soundfile as sf
    import torch

    wav = subprocess.run(["ffmpeg", "-i", "pipe:0", "-ar", "16000", "-ac", "1", "-f", "wav", "pipe:1"],
                         input=audio, capture_output=True, check=True).stdout
    samples, rate = sf.read(io.BytesIO(wav))
    processor, model, device = load()
    features = processor(samples, sampling_rate=rate, return_tensors="pt").input_features.to(device)
    with torch.no_grad():
        ids = model.generate(input_features=features, language="ne", task="transcribe")
    return processor.tokenizer.decode(ids[0], skip_special_tokens=True).strip()
