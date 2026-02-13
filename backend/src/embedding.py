"""Speaker embedding extraction using SpeechBrain ECAPA-TDNN.

Extracts 192-dimensional speaker embeddings from audio segments.
Used by the diarization module for speaker identification and clustering.
"""

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

import numpy as np
import numpy.typing as npt
import torch

logger = logging.getLogger(__name__)

# Minimum audio duration for reliable embedding extraction
MIN_EMBEDDING_DURATION = 1.5  # seconds
# Minimum RMS energy to consider audio as non-silence
MIN_RMS_ENERGY = 0.005


@dataclass(frozen=True)
class SpeakerEmbedding:
    """A speaker embedding vector with metadata.

    Attributes:
        vector: 192-dim L2-normalized embedding from ECAPA-TDNN
        duration: Source audio duration in seconds
        energy: RMS energy of source audio
    """

    vector: npt.NDArray[np.float32]
    duration: float
    energy: float

    def __post_init__(self):
        if self.vector.shape != (192,):
            raise ValueError(f"Embedding must be 192-dim, got {self.vector.shape}")
        if self.duration <= 0:
            raise ValueError(f"Duration must be > 0, got {self.duration}")
        # Defensive copy with write protection for true immutability
        vec = self.vector.copy()
        vec.flags.writeable = False
        object.__setattr__(self, "vector", vec)


class SpeakerEmbeddingExtractor:
    """Extracts speaker embeddings using SpeechBrain ECAPA-TDNN model.

    The model produces 192-dimensional L2-normalized embeddings suitable
    for cosine similarity comparison. Model is ~90MB on GPU.

    Attributes:
        device: Torch device for inference
        min_duration: Minimum audio duration for extraction (seconds)
    """

    def __init__(
        self,
        device: str = "cpu",
        min_duration: float = MIN_EMBEDDING_DURATION,
        cache_dir: Optional[str] = None,
    ):
        """Initialize the embedding extractor.

        Args:
            device: Torch device ("cuda" or "cpu")
            min_duration: Minimum audio duration in seconds
            cache_dir: Directory to cache the model (default: .cache/models/ecapa-tdnn)
        """
        self.device = device
        self.min_duration = min_duration
        self._model = None

        if cache_dir is None:
            self._cache_dir = str(Path(__file__).parent.parent / ".cache" / "models" / "ecapa-tdnn")
        else:
            self._cache_dir = cache_dir

        self._load_model()

    def _load_model(self) -> None:
        """Load the ECAPA-TDNN model from SpeechBrain."""
        try:
            from speechbrain.inference.speaker import EncoderClassifier

            logger.info(f"Loading ECAPA-TDNN model (device={self.device})...")
            self._model = EncoderClassifier.from_hparams(
                source="speechbrain/spkrec-ecapa-voxceleb",
                savedir=self._cache_dir,
                run_opts={"device": self.device},
            )
            logger.info("ECAPA-TDNN model loaded successfully")
        except ImportError:
            logger.warning(
                "SpeechBrain not available. Speaker embedding extraction disabled. "
                "Install speechbrain for speaker diarization."
            )
        except Exception as e:
            logger.error(f"Failed to load ECAPA-TDNN model: {e}")

    def extract(
        self,
        audio: npt.NDArray[np.float32],
        sample_rate: int = 16000,
    ) -> Optional[SpeakerEmbedding]:
        """Extract speaker embedding from audio.

        Returns None if audio is too short, too quiet, or model unavailable.

        Args:
            audio: Audio samples (float32, mono)
            sample_rate: Sample rate in Hz

        Returns:
            SpeakerEmbedding with 192-dim L2-normalized vector, or None
        """
        if self._model is None:
            return None

        duration = len(audio) / sample_rate
        if duration < self.min_duration:
            logger.debug(f"Audio too short for embedding: {duration:.2f}s < {self.min_duration}s")
            return None

        # Check energy (skip silence)
        energy = float(np.sqrt(np.mean(audio ** 2)))
        if energy < MIN_RMS_ENERGY:
            logger.debug(f"Audio too quiet for embedding: RMS={energy:.6f}")
            return None

        try:
            # Convert to torch tensor
            waveform = torch.tensor(audio, dtype=torch.float32).unsqueeze(0)

            # Extract embedding
            with torch.no_grad():
                embedding = self._model.encode_batch(waveform)

            # Convert to numpy, squeeze batch dim, ensure float32
            vector = embedding.squeeze().cpu().numpy().astype(np.float32)

            # L2-normalize
            norm = np.linalg.norm(vector)
            if norm == 0:
                logger.warning("Zero-norm embedding from model, discarding")
                return None
            vector = vector / norm

            return SpeakerEmbedding(
                vector=vector,
                duration=duration,
                energy=energy,
            )
        except Exception as e:
            logger.error(f"Embedding extraction failed: {e}")
            return None

    def extract_batch(
        self,
        segments: List[npt.NDArray[np.float32]],
        sample_rate: int = 16000,
    ) -> List[Optional[SpeakerEmbedding]]:
        """Extract embeddings from multiple audio segments.

        Args:
            segments: List of audio arrays (float32, mono)
            sample_rate: Sample rate in Hz

        Returns:
            List of SpeakerEmbedding (or None for failed extractions)
        """
        return [self.extract(seg, sample_rate) for seg in segments]

    @property
    def is_available(self) -> bool:
        """Check if the model is loaded and ready."""
        return self._model is not None
