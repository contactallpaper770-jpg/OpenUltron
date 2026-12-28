"""Piper French TTS backend using the SIWIS medium voice.

The 63 MB ONNX model is downloaded on first use and cached outside the app.
It is deliberately not embedded in the Android APK; Android uses its native
French TTS fallback while a linked desktop/server can use Piper directly.
"""
from __future__ import annotations

import hashlib
import io
import logging
import os
import threading
import wave
from pathlib import Path
from typing import Any, List
from urllib.request import Request, urlopen

from ultron.core.registry import TTSRegistry
from ultron.speech.tts import TTSBackend, TTSResult

logger = logging.getLogger(__name__)
VOICE_ID = "fr_FR-siwis-medium"
_MODEL_URL = "https://huggingface.co/speaches-ai/piper-fr_FR-siwis-medium/resolve/main/model.onnx"
_CONFIG_URL = "https://huggingface.co/speaches-ai/piper-fr_FR-siwis-medium/resolve/main/config.json"
# SHA-256 is checked when supplied by the deployment environment; Hugging Face
# does not expose a stable checksum in the repository metadata.
_MODEL_SHA256 = os.environ.get("OPENULTRON_PIPER_MODEL_SHA256", "")
_LOAD_LOCK = threading.RLock()


def _cache_dir() -> Path:
    return Path(os.environ.get("OPENULTRON_PIPER_CACHE", "~/.cache/openultron/piper/fr_FR-siwis-medium")).expanduser()


def _download(url: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "OpenUltron/1.0"})
    temporary = target.with_suffix(target.suffix + ".part")
    with urlopen(request, timeout=120) as response, temporary.open("wb") as output:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)
    temporary.replace(target)


def _ensure_files() -> tuple[Path, Path]:
    root = _cache_dir()
    model = root / "model.onnx"
    config = root / "config.json"
    with _LOAD_LOCK:
        if not model.exists():
            _download(_MODEL_URL, model)
        if _MODEL_SHA256:
            digest = hashlib.sha256(model.read_bytes()).hexdigest()
            if digest.lower() != _MODEL_SHA256.lower():
                model.unlink(missing_ok=True)
                raise RuntimeError("Le modèle Piper téléchargé ne correspond pas au SHA-256 configuré")
        if not config.exists():
            _download(_CONFIG_URL, config)
    return model, config


@TTSRegistry.register("piper")
class PiperTTSBackend(TTSBackend):
    backend_id = "piper"

    def __init__(self, *, model_path: str = "", config_path: str = "") -> None:
        self._model_path = Path(model_path).expanduser() if model_path else None
        self._config_path = Path(config_path).expanduser() if config_path else None
        self._voice: Any | None = None
        self._ready = False

    def _load(self) -> Any:
        with _LOAD_LOCK:
            if self._voice is not None:
                return self._voice
            try:
                from piper import PiperVoice
            except ImportError as exc:
                raise RuntimeError("Installez l'extra Python 'voice' pour utiliser Piper") from exc
            model, config = (_ensure_files() if not self._model_path else (self._model_path, self._config_path))
            if not model.exists() or not config or not config.exists():
                raise RuntimeError("Fichiers du modèle Piper introuvables")
            self._voice = PiperVoice.load(str(model), config_path=str(config))
            self._ready = True
            return self._voice

    def synthesize(self, text: str, *, voice_id: str = "", speed: float = 1.0, output_format: str = "wav") -> TTSResult:
        if output_format.lower() != "wav":
            raise ValueError("Le backend Piper produit uniquement du WAV")
        if not text.strip():
            raise ValueError("Le texte à synthétiser est vide")
        voice = self._load()
        try:
            from piper import SynthesisConfig
            synthesis = SynthesisConfig(length_scale=1.0 / max(0.25, min(speed, 4.0)))
            chunks = voice.synthesize(text, synthesis)
        except ImportError:
            chunks = voice.synthesize(text)
        pcm = b"".join(chunk.audio_int16_bytes for chunk in chunks)
        if not pcm:
            raise RuntimeError("Piper n'a produit aucun échantillon audio")
        output = io.BytesIO()
        with wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(22050)
            wav.writeframes(pcm)
        return TTSResult(audio=output.getvalue(), format="wav", duration_seconds=len(pcm) / (22050 * 2), voice_id=VOICE_ID, sample_rate=22050)

    def available_voices(self) -> List[str]:
        return [VOICE_ID]

    def health(self) -> bool:
        try:
            self._load()
            return self._ready
        except Exception:
            return False
