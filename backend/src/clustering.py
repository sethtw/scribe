"""Online speaker clustering for real-time diarization.

Maintains speaker centroids and assigns new embeddings to existing
speakers or creates new speaker clusters based on cosine similarity.
"""

import logging
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np
import numpy.typing as npt

from src.embedding import SpeakerEmbedding

logger = logging.getLogger(__name__)


@dataclass
class SpeakerCentroid:
    """Running centroid for a speaker cluster.

    Attributes:
        speaker_id: Unique speaker identifier (e.g., "speaker_0")
        centroid: L2-normalized centroid vector (192-dim)
        sample_count: Number of embeddings accumulated
        total_duration: Total audio duration contributing to this centroid
        last_seen_time: Last session time this speaker was active
    """

    speaker_id: str
    centroid: npt.NDArray[np.float32]
    sample_count: int = 0
    total_duration: float = 0.0
    last_seen_time: float = 0.0


class OnlineSpeakerClustering:
    """Online clustering for streaming speaker identification.

    Assigns speaker embeddings to existing clusters or creates new ones.
    Uses cosine similarity (via dot product on L2-normalized vectors).

    Attributes:
        similarity_threshold: Minimum cosine similarity to match a speaker
        max_speakers: Maximum number of speaker clusters
        min_samples_for_stable: Minimum samples before a speaker is considered stable
    """

    def __init__(
        self,
        similarity_threshold: float = 0.55,
        max_speakers: int = 10,
        min_samples_for_stable: int = 3,
    ):
        """Initialize online clustering.

        Args:
            similarity_threshold: Cosine similarity threshold for same-speaker [0.1-0.95]
            max_speakers: Maximum speakers to track [2-20]
            min_samples_for_stable: Samples needed before centroid is reliable
        """
        if not 0.1 <= similarity_threshold <= 0.95:
            raise ValueError(f"similarity_threshold must be in [0.1, 0.95], got {similarity_threshold}")
        if not 2 <= max_speakers <= 20:
            raise ValueError(f"max_speakers must be in [2, 20], got {max_speakers}")

        self.similarity_threshold = similarity_threshold
        self.max_speakers = max_speakers
        self.min_samples_for_stable = min_samples_for_stable
        self._centroids: List[SpeakerCentroid] = []
        self._next_speaker_id = 0

    def assign(
        self,
        embedding: SpeakerEmbedding,
        session_time: float = 0.0,
    ) -> Tuple[str, float]:
        """Assign an embedding to a speaker cluster.

        If the embedding is similar enough to an existing centroid, it's
        assigned to that speaker and the centroid is updated. Otherwise,
        a new speaker is created (unless at max_speakers limit).

        Args:
            embedding: Speaker embedding to assign
            session_time: Current session time in seconds

        Returns:
            Tuple of (speaker_id, similarity_score).
            similarity_score is 1.0 for new speakers.
        """
        if len(self._centroids) == 0:
            return self._create_speaker(embedding, session_time), 1.0

        # Compute similarities to all centroids
        similarities = self._compute_similarities(embedding.vector)
        best_idx = int(np.argmax(similarities))
        best_sim = float(similarities[best_idx])

        if best_sim >= self.similarity_threshold:
            # Match found - update centroid
            self._update_centroid(self._centroids[best_idx], embedding, session_time)
            return self._centroids[best_idx].speaker_id, best_sim

        # No match - create new speaker if under limit
        if len(self._centroids) < self.max_speakers:
            return self._create_speaker(embedding, session_time), 1.0

        # At speaker limit - force assignment to best match
        logger.warning(
            f"At max speakers ({self.max_speakers}), forcing assignment "
            f"to {self._centroids[best_idx].speaker_id} (sim={best_sim:.3f})"
        )
        self._update_centroid(self._centroids[best_idx], embedding, session_time)
        return self._centroids[best_idx].speaker_id, best_sim

    def _create_speaker(
        self,
        embedding: SpeakerEmbedding,
        session_time: float,
    ) -> str:
        """Create a new speaker cluster.

        Args:
            embedding: Initial embedding for the new speaker
            session_time: Current session time

        Returns:
            New speaker ID string
        """
        speaker_id = f"speaker_{self._next_speaker_id}"
        self._next_speaker_id += 1

        centroid = SpeakerCentroid(
            speaker_id=speaker_id,
            centroid=embedding.vector.copy(),
            sample_count=1,
            total_duration=embedding.duration,
            last_seen_time=session_time,
        )
        self._centroids.append(centroid)

        logger.info(f"New speaker created: {speaker_id} (total: {len(self._centroids)})")
        return speaker_id

    def _update_centroid(
        self,
        centroid: SpeakerCentroid,
        embedding: SpeakerEmbedding,
        session_time: float,
    ) -> None:
        """Update a centroid with a new embedding using duration-weighted running mean.

        Args:
            centroid: Existing centroid to update
            embedding: New embedding to incorporate
            session_time: Current session time
        """
        # Duration-weighted running mean
        total_weight = centroid.total_duration + embedding.duration
        if total_weight > 0:
            old_weight = centroid.total_duration / total_weight
            new_weight = embedding.duration / total_weight
            centroid.centroid = (old_weight * centroid.centroid + new_weight * embedding.vector).astype(np.float32)

            # Re-normalize to unit length
            norm = np.linalg.norm(centroid.centroid)
            if norm > 0:
                centroid.centroid = centroid.centroid / norm

        centroid.sample_count += 1
        centroid.total_duration += embedding.duration
        centroid.last_seen_time = session_time

    def _compute_similarities(
        self,
        vector: npt.NDArray[np.float32],
    ) -> npt.NDArray[np.float32]:
        """Compute cosine similarities between vector and all centroids.

        Since all vectors are L2-normalized, cosine similarity = dot product.

        Args:
            vector: Query embedding (192-dim, L2-normalized)

        Returns:
            Array of similarity scores, one per centroid
        """
        if len(self._centroids) == 0:
            return np.array([], dtype=np.float32)

        centroid_matrix = np.array([c.centroid for c in self._centroids], dtype=np.float32)
        return centroid_matrix @ vector

    def get_centroids(self) -> List[SpeakerCentroid]:
        """Get all current centroids.

        Returns:
            List of SpeakerCentroid objects
        """
        return list(self._centroids)

    def set_centroids(self, centroids: List[SpeakerCentroid]) -> None:
        """Set centroids (for loading from persistence).

        Re-normalizes all centroid vectors to handle float precision drift.

        Args:
            centroids: List of SpeakerCentroid to load
        """
        self._centroids = []
        max_id = -1
        for c in centroids:
            # Re-normalize to handle float precision drift from JSON roundtrip
            norm = np.linalg.norm(c.centroid)
            if norm > 0:
                c.centroid = (c.centroid / norm).astype(np.float32)
            self._centroids.append(c)
            # Track highest speaker ID to avoid collisions
            try:
                id_num = int(c.speaker_id.split("_")[1])
                max_id = max(max_id, id_num)
            except (IndexError, ValueError):
                pass

        self._next_speaker_id = max_id + 1
        logger.info(f"Loaded {len(self._centroids)} centroids, next ID: speaker_{self._next_speaker_id}")

    def reset(self) -> None:
        """Clear all clusters and reset state."""
        self._centroids = []
        self._next_speaker_id = 0
        logger.info("Speaker clustering reset")

    @property
    def speaker_count(self) -> int:
        """Number of active speaker clusters."""
        return len(self._centroids)
